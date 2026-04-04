from functools import lru_cache

import ccxt

from app.services.registry import SUPPORTED_EXCHANGES


EXCHANGE_CLASS_MAP = {
    "binance": ccxt.binance,
    "coinbase": ccxt.coinbase,
    "kraken": ccxt.kraken,
    "okx": ccxt.okx,
    "bybit": ccxt.bybit,
}

SUPPORTED_MARKET_TYPE_ALIASES = {
    "spot": "spot",
    "perpetual": "perpetual",
    "perp": "perpetual",
    "swap": "perpetual",
    "future": "perpetual",
}


def normalize_exchange_id(exchange: str) -> str:
    normalized = exchange.strip().lower()
    if normalized not in SUPPORTED_EXCHANGES:
        raise ValueError(
            f"Unsupported exchange '{exchange}'. Supported exchanges: {SUPPORTED_EXCHANGES}"
        )
    return normalized


def normalize_market_type(market_type: str) -> str:
    normalized = market_type.strip().lower()
    if normalized not in SUPPORTED_MARKET_TYPE_ALIASES:
        raise ValueError(
            "Unsupported market_type. Use one of: "
            f"{sorted(SUPPORTED_MARKET_TYPE_ALIASES.keys())}"
        )
    return SUPPORTED_MARKET_TYPE_ALIASES[normalized]


def parse_symbol_parts(symbol: str) -> tuple[str, str]:
    raw = symbol.strip().upper()
    if "/" not in raw:
        raise ValueError(
            f"Invalid symbol '{symbol}'. Expected format like 'BTC/USDT' or 'BTC/USD'."
        )

    base, quote = raw.split("/", 1)
    quote = quote.split(":", 1)[0]
    return base.strip(), quote.strip()


@lru_cache(maxsize=16)
def get_exchange_client(exchange: str):
    normalized = normalize_exchange_id(exchange)
    exchange_class = EXCHANGE_CLASS_MAP[normalized]

    client = exchange_class(
        {
            "enableRateLimit": True,
            "timeout": 15000,
        }
    )

    client.load_markets()
    return client


@lru_cache(maxsize=1024)
def resolve_symbol(exchange: str, symbol: str, market_type: str = "spot") -> str:
    normalized_exchange = normalize_exchange_id(exchange)
    normalized_market_type = normalize_market_type(market_type)
    client = get_exchange_client(normalized_exchange)

    base, quote = parse_symbol_parts(symbol)
    candidates = []

    for market in client.markets.values():
        market_base = str(market.get("base") or "").upper()
        market_quote = str(market.get("quote") or "").upper()

        if market_base != base or market_quote != quote:
            continue

        if normalized_market_type == "spot" and market.get("spot"):
            candidates.append(market)
        elif normalized_market_type == "perpetual" and (
            market.get("swap") or market.get("future")
        ):
            candidates.append(market)

    if not candidates:
        raise ValueError(
            f"No {normalized_market_type} market found for {symbol} on {normalized_exchange}."
        )

    def _score(market: dict) -> tuple[int, int, int]:
        is_swap = 1 if market.get("swap") else 0
        is_linear = 1 if market.get("linear") else 0
        is_active = 1 if market.get("active", True) else 0
        return (is_active, is_swap, is_linear)

    best_market = sorted(candidates, key=_score, reverse=True)[0]
    return best_market["symbol"]