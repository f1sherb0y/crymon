# User's Force Orders (USER\_DATA)

## API Description[](/docs/derivatives/usds-margined-futures/trade/rest-api/Users-Force-Orders#api-description "Direct link to API Description")

Query user's Force Orders

## HTTP Request[](/docs/derivatives/usds-margined-futures/trade/rest-api/Users-Force-Orders#http-request "Direct link to HTTP Request")

GET `/fapi/v1/forceOrders`

## Request Weight[](/docs/derivatives/usds-margined-futures/trade/rest-api/Users-Force-Orders#request-weight "Direct link to Request Weight")

**20** with symbol, **50** without symbol

## Request Parameters[](/docs/derivatives/usds-margined-futures/trade/rest-api/Users-Force-Orders#request-parameters "Direct link to Request Parameters")

| Name | Type | Mandatory | Description |
| --- | --- | --- | --- |
| symbol | STRING | NO |  |
| autoCloseType | ENUM | NO | "LIQUIDATION" for liquidation orders, "ADL" for ADL orders. |
| startTime | LONG | NO |  |
| endTime | LONG | NO |  |
| limit | INT | NO | Default 50; max 100. |
| recvWindow | LONG | NO |  |
| timestamp | LONG | YES |  |

> * If "autoCloseType" is not sent, orders with both of the types will be returned
> * If "startTime" is not sent, data within 7 days before "endTime" can be queried

## Response Example[](/docs/derivatives/usds-margined-futures/trade/rest-api/Users-Force-Orders#response-example "Direct link to Response Example")

```
[  
  {  
  	"orderId": 6071832819,   
  	"symbol": "BTCUSDT",   
  	"status": "FILLED",   
  	"clientOrderId": "autoclose-1596107620040000020",   
  	"price": "10871.09",   
  	"avgPrice": "10913.21000",   
  	"origQty": "0.001",   
  	"executedQty": "0.001",   
  	"cumQuote": "10.91321",   
  	"timeInForce": "IOC",   
  	"type": "LIMIT",   
  	"reduceOnly": false,   
  	"closePosition": false,   
  	"side": "SELL",   
  	"positionSide": "BOTH",   
  	"stopPrice": "0",   
  	"workingType": "CONTRACT_PRICE",   
  	"origType": "LIMIT",   
  	"time": 1596107620044,   
  	"updateTime": 1596107620087  
  }  
  {  
   	"orderId": 6072734303,   
   	"symbol": "BTCUSDT",   
   	"status": "FILLED",   
   	"clientOrderId": "adl_autoclose",   
   	"price": "11023.14",   
   	"avgPrice": "10979.82000",   
   	"origQty": "0.001",   
   	"executedQty": "0.001",   
   	"cumQuote": "10.97982",   
   	"timeInForce": "GTC",   
   	"type": "LIMIT",   
   	"reduceOnly": false,   
   	"closePosition": false,   
   	"side": "BUY",   
   	"positionSide": "SHORT",   
   	"stopPrice": "0",   
   	"workingType": "CONTRACT_PRICE",   
   	"origType": "LIMIT",   
   	"time": 1596110725059,   
   	"updateTime": 1596110725071  
  }  
]
```