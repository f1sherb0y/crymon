#!/usr/bin/env python3
"""Scrape Binance derivatives docs listed in ``list.html``.

The script reads the saved sidebar HTML (``list.html``) to discover every
``/docs/derivatives`` link, downloads each page from developers.binance.com, pulls
the <div class="theme-doc-markdown markdown"> fragment, and stores it locally.
Content can be exported as HTML, Markdown, or plain text via ``--export-format``.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Tuple
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from markdownify import markdownify as md_convert


DEFAULT_BASE_URL = "https://developers.binance.com"
DEFAULT_TOC = Path(__file__).with_name("list.html")
DEFAULT_OUTPUT_DIR = Path(__file__).parent / "docs"
DEFAULT_USER_AGENT = "binance-derivatives-scraper/1.0"
SUPPORTED_FORMATS = ("html", "markdown", "text")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scrape Binance derivatives docs")
    parser.add_argument(
        "--toc",
        type=Path,
        default=DEFAULT_TOC,
        help="Path to the saved sidebar HTML (default: api-docs/list.html)",
    )
    parser.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
        help="Public base URL that hosts the docs",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Destination directory for scraped docs",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.0,
        help="Optional sleep (seconds) between requests to avoid rate limits",
    )
    parser.add_argument(
        "--max-links",
        type=int,
        default=None,
        help="Only scrape the first N links from the TOC (debugging)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Re-download docs even if the local copy already exists",
    )
    parser.add_argument(
        "--user-agent",
        default=DEFAULT_USER_AGENT,
        help="Custom User-Agent header for outgoing requests",
    )
    parser.add_argument(
        "--export-format",
        default="markdown",
        choices=SUPPORTED_FORMATS,
        help="Store docs as html, markdown, or plain text (default: markdown)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=("CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"),
        help="Runtime verbosity",
    )
    return parser.parse_args()


def read_toc_links(toc_path: Path) -> List[str]:
    html = toc_path.read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    seen = set()
    links: List[str] = []
    for tag in soup.select("a.menu__link"):
        href = (tag.get("href") or "").strip()
        if not href or href.startswith("http"):
            continue
        if not href.startswith("/docs/derivatives"):
            continue
        if href in seen:
            continue
        seen.add(href)
        links.append(href)
    return links


def build_http_session(user_agent: str) -> requests.Session:
    session = requests.Session()
    retries = Retry(
        total=5,
        backoff_factor=1.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
        respect_retry_after_header=True,
    )
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update(
        {
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
    )
    return session


def scrape_doc(session: requests.Session, url: str) -> tuple[str, str | None]:
    response = session.get(url, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    container = soup.select_one("div.theme-doc-markdown.markdown")
    if container is None:
        raise RuntimeError(f"Could not find doc container in {url}")
    title_tag = container.find(["h1", "h2"])
    title = title_tag.get_text(strip=True) if title_tag else None
    return str(container), title


def sanitize_doc_path(doc_path: str) -> List[str]:
    trimmed = doc_path.split("?", 1)[0].split("#", 1)[0]
    trimmed = trimmed.strip("/")
    if trimmed.startswith("docs/"):
        trimmed = trimmed.split("/", 1)[1]
    parts = [segment for segment in trimmed.split("/") if segment]
    return parts or ["index"]


def save_doc(
    output_dir: Path,
    doc_path: str,
    content: str,
    overwrite: bool,
    extension: str,
) -> Path:
    doc_parts = sanitize_doc_path(doc_path)
    filename = doc_parts[-1]
    parent_dir = output_dir.joinpath(*doc_parts[:-1]) if len(doc_parts) > 1 else output_dir
    parent_dir.mkdir(parents=True, exist_ok=True)
    doc_path_output = parent_dir / f"{filename}.{extension}"
    if doc_path_output.exists() and not overwrite:
        return doc_path_output
    doc_path_output.write_text(content, encoding="utf-8")
    return doc_path_output


def write_manifest(output_dir: Path, manifest: list[dict]) -> None:
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "document_count": len(manifest),
        "documents": manifest,
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def soup_to_plain_text(soup: BeautifulSoup) -> str:
    text = soup.get_text(separator="\n")
    lines = [line.rstrip() for line in text.splitlines()]
    filtered = [line for line in lines if line.strip()]
    return "\n".join(filtered)


def html_fragment_to_markdown(html_fragment: str) -> str:
    markdown = md_convert(html_fragment, heading_style="ATX", strong_em_symbol="*")
    return markdown.strip()


def convert_fragment(html_fragment: str, export_format: str) -> Tuple[str, str]:
    if export_format == "html":
        return html_fragment, "html"
    if export_format == "markdown":
        return html_fragment_to_markdown(html_fragment), "md"
    soup = BeautifulSoup(html_fragment, "html.parser")
    return soup_to_plain_text(soup), "txt"


def main() -> int:
    args = parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level), format="%(levelname)s %(message)s")

    if not args.toc.is_file():
        logging.error("TOC file %s does not exist", args.toc)
        return 1

    links = read_toc_links(args.toc)
    if args.max_links is not None:
        links = links[: args.max_links]
    if not links:
        logging.error("No /docs/derivatives links were found in %s", args.toc)
        return 1

    session = build_http_session(args.user_agent)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    manifest: list[dict] = []
    total = len(links)
    for idx, doc_path in enumerate(links, 1):
        url = urljoin(args.base_url, doc_path)
        logging.info("[%s/%s] Fetching %s", idx, total, url)
        try:
            html_fragment, title = scrape_doc(session, url)
            converted_content, extension = convert_fragment(html_fragment, args.export_format)
        except Exception as exc:  # pylint: disable=broad-except
            logging.error("Failed to scrape %s: %s", url, exc)
            continue

        timestamp = datetime.now(timezone.utc).isoformat()
        html_path = save_doc(
            args.output_dir,
            doc_path,
            converted_content,
            overwrite=args.overwrite,
            extension=extension,
        )
        manifest.append(
            {
                "url": url,
                "title": title,
                "source_path": doc_path,
                "output": str(html_path.relative_to(args.output_dir)),
                "captured_at": timestamp,
                "format": args.export_format,
            }
        )

        if args.delay:
            time.sleep(args.delay)

    write_manifest(args.output_dir, manifest)
    logging.info("Saved %s documents under %s", len(manifest), args.output_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
