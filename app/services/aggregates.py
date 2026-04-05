from app.schemas.aggregate import (
    MultiExchangePriceItem,
    MultiExchangePricesResponse,
)
from app.services.market_data import fetch_price
from app.services.registry import (
    RECOMMENDED_LIVE_EXCHANGES,
    SERVICE_NAME,
    SUPPORTED_EXCHANGES,
)


def _parse_exchange_list(exchanges: str | None) -> list[str]:
    if exchanges is None:
        return list(RECOMMENDED_LIVE_EXCHANGES)

    raw = exchanges.strip().lower()
    if raw in ("", "recommended", "default", "live"):
        return list(RECOMMENDED_LIVE_EXCHANGES)

    if raw in ("all", "*"):
        return list(SUPPORTED_EXCHANGES)

    parsed = []
    for part in exchanges.split(","):
        exchange = part.strip().lower()
        if not exchange:
            continue
        if exchange not in SUPPORTED_EXCHANGES:
            raise ValueError(
                f"Unsupported exchange '{exchange}'. Supported exchanges: {SUPPORTED_EXCHANGES}"
            )
        if exchange not in parsed:
            parsed.append(exchange)

    if not parsed:
        raise ValueError("No valid exchanges were provided.")

    return parsed


def fetch_multi_exchange_prices(
    symbol: str,
    market_type: str = "spot",
    exchanges: str | None = None,
) -> MultiExchangePricesResponse:
    exchange_list = _parse_exchange_list(exchanges)
    results: list[MultiExchangePriceItem] = []

    for exchange in exchange_list:
        try:
            response = fetch_price(
                exchange=exchange,
                symbol=symbol,
                market_type=market_type,
            )

            results.append(
                MultiExchangePriceItem(
                    exchange=response.exchange,
                    market_type=response.market_type,
                    symbol=response.symbol,
                    resolved_symbol=response.resolved_symbol,
                    timestamp=response.timestamp,
                    price=response.price,
                    bid=response.bid,
                    ask=response.ask,
                    volume_24h=response.volume_24h,
                    latency_ms=response.latency_ms,
                    status="ok",
                    error=None,
                )
            )
        except Exception as exc:
            results.append(
                MultiExchangePriceItem(
                    exchange=exchange,
                    market_type=market_type,
                    symbol=symbol.upper(),
                    resolved_symbol=None,
                    timestamp=None,
                    price=None,
                    bid=None,
                    ask=None,
                    volume_24h=None,
                    latency_ms=None,
                    status="error",
                    error=str(exc),
                )
            )

    successful = [item for item in results if item.status == "ok" and item.price is not None]
    successful_count = len(successful)
    failed_count = len(results) - successful_count

    lowest_price = None
    highest_price = None
    price_range = None
    lowest_price_exchange = None
    highest_price_exchange = None

    if successful:
        lowest_item = min(successful, key=lambda x: x.price)
        highest_item = max(successful, key=lambda x: x.price)

        lowest_price = lowest_item.price
        highest_price = highest_item.price
        lowest_price_exchange = lowest_item.exchange
        highest_price_exchange = highest_item.exchange

        if lowest_price is not None and highest_price is not None:
            price_range = highest_price - lowest_price

    return MultiExchangePricesResponse(
        service=SERVICE_NAME,
        status="ok",
        source="ccxt",
        symbol=symbol.upper(),
        market_type=market_type,
        exchanges_requested=exchange_list,
        successful_count=successful_count,
        failed_count=failed_count,
        lowest_price=lowest_price,
        highest_price=highest_price,
        price_range=price_range,
        lowest_price_exchange=lowest_price_exchange,
        highest_price_exchange=highest_price_exchange,
        results=results,
    )