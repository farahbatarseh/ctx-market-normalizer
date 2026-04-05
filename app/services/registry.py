SERVICE_NAME = "ctx-market-normalizer"
SERVICE_VERSION = "0.1.3"

SUPPORTED_EXCHANGES = [
    "binance",
    "coinbase",
    "kraken",
    "okx",
    "bybit",
]

RECOMMENDED_LIVE_EXCHANGES = [
    "kraken",
    "coinbase",
    "okx",
]

OPTIONAL_EXCHANGES = [
    "binance",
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