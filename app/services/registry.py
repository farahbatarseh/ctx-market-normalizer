SERVICE_NAME = "ctx-market-normalizer"
SERVICE_VERSION = "0.1.2"

SUPPORTED_EXCHANGES = [
    "binance",
    "coinbase",
    "kraken",
    "okx",
    "bybit",
]

SUPPORTED_MARKET_TYPES = [
    "spot",
    "perpetual",
]

SUPPORTED_TOOLS = [
    "server_status",
    "get_supported_exchanges",
    "get_prices",
    "get_orderbook",
    "get_market_snapshot",
    "get_funding_rates",
    "get_multi_exchange_prices",
]

TICKER_CACHE_TTL_SECONDS = 2
ORDERBOOK_CACHE_TTL_SECONDS = 2
FUNDING_CACHE_TTL_SECONDS = 5