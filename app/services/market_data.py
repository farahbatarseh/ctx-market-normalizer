import time

from app.adapters.exchange_factory import (
    get_exchange_client,
    normalize_exchange_id,
    normalize_market_type,
    resolve_symbol,
)
from app.schemas.market import (
    FundingRateResponse,
    MarketSnapshotResponse,
    OrderBookLevel,
    OrderBookResponse,
    PriceResponse,
)
from app.services.registry import (
    FUNDING_CACHE_TTL_SECONDS,
    ORDERBOOK_CACHE_TTL_SECONDS,
    SERVICE_NAME,
    TICKER_CACHE_TTL_SECONDS,
)
from app.utils.cache import ttl_cache


def _to_float(value):
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _latency_ms(start_perf: float) -> float:
    return round((time.perf_counter() - start_perf) * 1000.0, 3)


@ttl_cache(ttl_seconds=TICKER_CACHE_TTL_SECONDS)
def _fetch_ticker_cached(exchange: str, resolved_symbol: str):
    client = get_exchange_client(exchange)
    return client.fetch_ticker(resolved_symbol)


@ttl_cache(ttl_seconds=ORDERBOOK_CACHE_TTL_SECONDS)
def _fetch_orderbook_cached(exchange: str, resolved_symbol: str, depth: int):
    client = get_exchange_client(exchange)
    return client.fetch_order_book(resolved_symbol, limit=depth)


@ttl_cache(ttl_seconds=FUNDING_CACHE_TTL_SECONDS)
def _fetch_funding_rate_cached(exchange: str, resolved_symbol: str):
    client = get_exchange_client(exchange)

    if client.has.get("fetchFundingRate"):
        return client.fetch_funding_rate(resolved_symbol)

    if client.has.get("fetchFundingRates"):
        funding_map = client.fetch_funding_rates([resolved_symbol])
        if isinstance(funding_map, dict):
            funding = funding_map.get(resolved_symbol)
            if funding is not None:
                return funding
            if funding_map:
                return next(iter(funding_map.values()))

    raise ValueError(f"{exchange} does not expose funding rates through CCXT.")


def fetch_price(exchange: str, symbol: str, market_type: str = "spot") -> PriceResponse:
    start_perf = time.perf_counter()
    normalized_exchange = normalize_exchange_id(exchange)
    normalized_market_type = normalize_market_type(market_type)
    resolved_symbol = resolve_symbol(normalized_exchange, symbol, normalized_market_type)

    ticker = _fetch_ticker_cached(normalized_exchange, resolved_symbol)

    return PriceResponse(
        service=SERVICE_NAME,
        status="ok",
        source="ccxt",
        exchange=normalized_exchange,
        market_type=normalized_market_type,
        symbol=symbol.upper(),
        resolved_symbol=resolved_symbol,
        timestamp=ticker.get("timestamp"),
        price=_to_float(ticker.get("last"))
        or _to_float(ticker.get("close"))
        or _to_float(ticker.get("bid"))
        or _to_float(ticker.get("ask")),
        bid=_to_float(ticker.get("bid")),
        ask=_to_float(ticker.get("ask")),
        volume_24h=_to_float(ticker.get("baseVolume"))
        or _to_float(ticker.get("quoteVolume")),
        latency_ms=_latency_ms(start_perf),
    )


def fetch_orderbook(
    exchange: str,
    symbol: str,
    market_type: str = "spot",
    depth: int = 10,
) -> OrderBookResponse:
    start_perf = time.perf_counter()
    normalized_exchange = normalize_exchange_id(exchange)
    normalized_market_type = normalize_market_type(market_type)
    resolved_symbol = resolve_symbol(normalized_exchange, symbol, normalized_market_type)

    depth = max(1, min(int(depth), 50))
    orderbook = _fetch_orderbook_cached(normalized_exchange, resolved_symbol, depth)

    bids = [
        OrderBookLevel(price=float(level[0]), amount=float(level[1]))
        for level in orderbook.get("bids", [])[:depth]
        if len(level) >= 2
    ]
    asks = [
        OrderBookLevel(price=float(level[0]), amount=float(level[1]))
        for level in orderbook.get("asks", [])[:depth]
        if len(level) >= 2
    ]

    best_bid = bids[0].price if bids else None
    best_ask = asks[0].price if asks else None
    spread = (best_ask - best_bid) if (best_bid is not None and best_ask is not None) else None

    return OrderBookResponse(
        service=SERVICE_NAME,
        status="ok",
        source="ccxt",
        exchange=normalized_exchange,
        market_type=normalized_market_type,
        symbol=symbol.upper(),
        resolved_symbol=resolved_symbol,
        timestamp=orderbook.get("timestamp"),
        depth=depth,
        bids=bids,
        asks=asks,
        best_bid=best_bid,
        best_ask=best_ask,
        spread=spread,
        latency_ms=_latency_ms(start_perf),
    )


def fetch_market_snapshot(
    exchange: str,
    symbol: str,
    market_type: str = "spot",
    depth: int = 10,
) -> MarketSnapshotResponse:
    start_perf = time.perf_counter()
    normalized_exchange = normalize_exchange_id(exchange)
    normalized_market_type = normalize_market_type(market_type)
    resolved_symbol = resolve_symbol(normalized_exchange, symbol, normalized_market_type)

    depth = max(1, min(int(depth), 50))

    ticker = _fetch_ticker_cached(normalized_exchange, resolved_symbol)
    orderbook = _fetch_orderbook_cached(normalized_exchange, resolved_symbol, depth)

    best_bid = None
    best_bid_size = None
    if orderbook.get("bids"):
        first_bid = orderbook["bids"][0]
        if len(first_bid) >= 2:
            best_bid = _to_float(first_bid[0])
            best_bid_size = _to_float(first_bid[1])

    best_ask = None
    best_ask_size = None
    if orderbook.get("asks"):
        first_ask = orderbook["asks"][0]
        if len(first_ask) >= 2:
            best_ask = _to_float(first_ask[0])
            best_ask_size = _to_float(first_ask[1])

    spread = (best_ask - best_bid) if (best_bid is not None and best_ask is not None) else None

    return MarketSnapshotResponse(
        service=SERVICE_NAME,
        status="ok",
        source="ccxt",
        exchange=normalized_exchange,
        market_type=normalized_market_type,
        symbol=symbol.upper(),
        resolved_symbol=resolved_symbol,
        timestamp=ticker.get("timestamp") or orderbook.get("timestamp"),
        price=_to_float(ticker.get("last"))
        or _to_float(ticker.get("close"))
        or best_bid
        or best_ask,
        bid=_to_float(ticker.get("bid")) or best_bid,
        ask=_to_float(ticker.get("ask")) or best_ask,
        spread=spread,
        volume_24h=_to_float(ticker.get("baseVolume"))
        or _to_float(ticker.get("quoteVolume")),
        best_bid_size=best_bid_size,
        best_ask_size=best_ask_size,
        depth=depth,
        latency_ms=_latency_ms(start_perf),
    )


def fetch_funding_rate(
    exchange: str,
    symbol: str,
    market_type: str = "perpetual",
) -> FundingRateResponse:
    start_perf = time.perf_counter()
    normalized_exchange = normalize_exchange_id(exchange)
    normalized_market_type = normalize_market_type(market_type)

    if normalized_market_type != "perpetual":
        raise ValueError("Funding rates are only supported for perpetual markets.")

    resolved_symbol = resolve_symbol(normalized_exchange, symbol, normalized_market_type)
    funding = _fetch_funding_rate_cached(normalized_exchange, resolved_symbol)

    if not funding:
        raise ValueError(
            f"No funding rate data returned for {resolved_symbol} on {normalized_exchange}."
        )

    return FundingRateResponse(
        service=SERVICE_NAME,
        status="ok",
        source="ccxt",
        exchange=normalized_exchange,
        market_type="perpetual",
        symbol=symbol.upper(),
        resolved_symbol=resolved_symbol,
        timestamp=funding.get("timestamp"),
        funding_rate=_to_float(funding.get("fundingRate")),
        next_funding_timestamp=funding.get("nextFundingTimestamp"),
        mark_price=_to_float(funding.get("markPrice")),
        index_price=_to_float(funding.get("indexPrice")),
        interval=funding.get("interval"),
        latency_ms=_latency_ms(start_perf),
    )