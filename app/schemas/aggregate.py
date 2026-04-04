from typing import Literal

from pydantic import BaseModel, Field


class MultiExchangePriceItem(BaseModel):
    exchange: str = Field(description="Normalized exchange identifier.")
    market_type: str = Field(description="Market category used for symbol resolution.")
    symbol: str = Field(description="Unified input symbol.")
    resolved_symbol: str | None = Field(
        default=None,
        description="Exchange-native resolved symbol if resolution succeeded.",
    )
    timestamp: int | None = Field(
        default=None,
        description="Exchange timestamp in milliseconds if available.",
    )
    price: float | None = Field(
        default=None,
        description="Last traded or best available price.",
    )
    bid: float | None = Field(
        default=None,
        description="Best bid if available.",
    )
    ask: float | None = Field(
        default=None,
        description="Best ask if available.",
    )
    volume_24h: float | None = Field(
        default=None,
        description="24h volume if available.",
    )
    latency_ms: float | None = Field(
        default=None,
        description="Internal adapter latency in milliseconds.",
    )
    status: Literal["ok", "error"] = Field(description="Per-exchange request status.")
    error: str | None = Field(
        default=None,
        description="Error message if the exchange request failed.",
    )


class MultiExchangePricesResponse(BaseModel):
    service: str = Field(description="Internal service name.")
    status: Literal["ok"] = Field(description="Overall request status.")
    source: str = Field(description="Underlying adapter/provider.")
    symbol: str = Field(description="Unified input symbol.")
    market_type: str = Field(description="Market category used for symbol resolution.")
    exchanges_requested: list[str] = Field(description="Normalized exchanges queried.")
    successful_count: int = Field(description="Number of successful exchange reads.")
    failed_count: int = Field(description="Number of failed exchange reads.")
    lowest_price: float | None = Field(description="Lowest successful price across exchanges.")
    highest_price: float | None = Field(description="Highest successful price across exchanges.")
    price_range: float | None = Field(description="Highest minus lowest successful price.")
    lowest_price_exchange: str | None = Field(description="Exchange with the lowest price.")
    highest_price_exchange: str | None = Field(description="Exchange with the highest price.")
    results: list[MultiExchangePriceItem] = Field(
        description="Per-exchange normalized results."
    )