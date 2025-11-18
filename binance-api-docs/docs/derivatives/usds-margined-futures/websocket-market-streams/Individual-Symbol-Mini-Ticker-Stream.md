# Individual Symbol Mini Ticker Stream

## Stream Description[](/docs/derivatives/usds-margined-futures/websocket-market-streams/Individual-Symbol-Mini-Ticker-Stream#stream-description "Direct link to Stream Description")

24hr rolling window mini-ticker statistics for a single symbol. These are NOT the statistics of the UTC day, but a 24hr rolling window from requestTime to 24hrs before.

## Stream Name[](/docs/derivatives/usds-margined-futures/websocket-market-streams/Individual-Symbol-Mini-Ticker-Stream#stream-name "Direct link to Stream Name")

`<symbol>@miniTicker`

## Update Speed[](/docs/derivatives/usds-margined-futures/websocket-market-streams/Individual-Symbol-Mini-Ticker-Stream#update-speed "Direct link to Update Speed")

**2s**

## Response Example[](/docs/derivatives/usds-margined-futures/websocket-market-streams/Individual-Symbol-Mini-Ticker-Stream#response-example "Direct link to Response Example")

```
  {  
    "e": "24hrMiniTicker",  // Event type  
    "E": 123456789,         // Event time  
    "s": "BTCUSDT",         // Symbol  
    "c": "0.0025",          // Close price  
    "o": "0.0010",          // Open price  
    "h": "0.0025",          // High price  
    "l": "0.0010",          // Low price  
    "v": "10000",           // Total traded base asset volume  
    "q": "18"               // Total traded quote asset volume  
  }
```