from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.schemas.aggregate import MultiExchangePricesResponse
from app.schemas.common import HealthResponse, SupportedExchangesResponse
from app.schemas.market import (
    FundingRateResponse,
    MarketSnapshotResponse,
    OrderBookResponse,
    PriceResponse,
)
from app.services.aggregates import fetch_multi_exchange_prices
from app.services.market_data import (
    fetch_funding_rate,
    fetch_market_snapshot,
    fetch_orderbook,
    fetch_price,
)
from app.services.registry import (
    OPTIONAL_EXCHANGES,
    RECOMMENDED_LIVE_EXCHANGES,
    SERVICE_NAME,
    SERVICE_VERSION,
    SUPPORTED_EXCHANGES,
    SUPPORTED_MARKET_TYPES,
    SUPPORTED_TOOLS,
)

mcp = FastMCP(
    name=SERVICE_NAME,
    mask_error_details=True,
)


@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> JSONResponse:
    return JSONResponse(
        {
            "service": SERVICE_NAME,
            "status": "ok",
            "version": SERVICE_VERSION,
            "tools": SUPPORTED_TOOLS,
            "recommended_exchanges": RECOMMENDED_LIVE_EXCHANGES,
        }
    )


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "idempotentHint": True,
        "openWorldHint": False,
    }
)
def server_status() -> HealthResponse:
    """Return basic health and version information for this MCP server."""
    return HealthResponse(
        service=SERVICE_NAME,
        status="ok",
        version=SERVICE_VERSION,
        mode="execute",
        supported_tools=SUPPORTED_TOOLS,
    )


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "idempotentHint": True,
        "openWorldHint": False,
    }
)
def get_supported_exchanges() -> SupportedExchangesResponse:
    """List the exchanges, market types, and tools currently supported."""
    return SupportedExchangesResponse(
        service=SERVICE_NAME,
        exchanges=SUPPORTED_EXCHANGES,
        recommended_exchanges=RECOMMENDED_LIVE_EXCHANGES,
        optional_exchanges=OPTIONAL_EXCHANGES,
        market_types=SUPPORTED_MARKET_TYPES,
        tools=SUPPORTED_TOOLS,
    )


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "idempotentHint": True,
        "openWorldHint": False,
    }
)
def get_prices(
    exchange: str,
    symbol: str,
    market_type: str = "spot",
) -> PriceResponse:
    """Get the latest normalized price snapshot for one symbol on one exchange."""
    return fetch_price(exchange=exchange, symbol=symbol, market_type=market_type)


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "idempotentHint": True,
        "openWorldHint": False,
    }
)
def get_orderbook(
    exchange: str,
    symbol: str,
    market_type: str = "spot",
    depth: int = 10,
) -> OrderBookResponse:
    """Get a normalized order book for one symbol on one exchange."""
    return fetch_orderbook(
        exchange=exchange,
        symbol=symbol,
        market_type=market_type,
        depth=depth,
    )


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "idempotentHint": True,
        "openWorldHint": False,
    }
)
def get_market_snapshot(
    exchange: str,
    symbol: str,
    market_type: str = "spot",
    depth: int = 10,
) -> MarketSnapshotResponse:
    """Get a compact market snapshot combining ticker and top-of-book data."""
    return fetch_market_snapshot(
        exchange=exchange,
        symbol=symbol,
        market_type=market_type,
        depth=depth,
    )


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "idempotentHint": True,
        "openWorldHint": False,
    }
)
def get_funding_rates(
    exchange: str,
    symbol: str,
    market_type: str = "perpetual",
) -> FundingRateResponse:
    """Get the current funding rate snapshot for one perpetual market."""
    return fetch_funding_rate(
        exchange=exchange,
        symbol=symbol,
        market_type=market_type,
    )


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "idempotentHint": True,
        "openWorldHint": False,
    }
)
def get_multi_exchange_prices(
    symbol: str,
    market_type: str = "spot",
    exchanges: str = "recommended",
) -> MultiExchangePricesResponse:
    """Get normalized prices for one symbol across multiple exchanges at once."""
    return fetch_multi_exchange_prices(
        symbol=symbol,
        market_type=market_type,
        exchanges=exchanges,
    )


if __name__ == "__main__":
    mcp.run()