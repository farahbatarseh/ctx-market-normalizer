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

## Local development

Create and activate a virtual environment, then install requirements:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt