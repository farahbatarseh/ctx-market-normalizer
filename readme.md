# ctx-market-normalizer

Cross-exchange market data normalizer MCP server for AI agents and trading developers.

## What it does

This MCP server normalizes fragmented exchange APIs into a typed contract for:

- `get_prices`
- `get_orderbook`
- `get_market_snapshot`
- `get_funding_rates`
- `get_multi_exchange_prices`

Supported exchanges in the current version:

- Binance
- Coinbase
- Kraken
- OKX
- Bybit

Recommended hosted demo exchanges:

- Kraken
- Coinbase
- OKX

Note: some exchanges may block specific cloud regions, so the hosted public demo defaults to the recommended set above.
Supported market types:

- `spot`
- `perpetual`

## Why it exists

Multi-exchange integration is annoying and fragile because exchanges differ in:

- symbol formats
- market identifiers
- order book structures
- timestamps
- funding metadata
- endpoint quirks

This server gives one normalized interface on top of those differences.


### Multi-exchange prices

- symbol: `BTC/USDT`
- market_type: `spot`
- exchanges: `recommended`

Or explicitly:

- exchanges: `kraken,coinbase,okx`