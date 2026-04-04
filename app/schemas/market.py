from typing import Literal

from pydantic import BaseModel, Field


class OrderBookLevel(BaseModel):
    price: float = Field(description="Price level.")
    amount: float = Field(description="Available amount at this level.")


class PriceResponse(BaseModel):
    service: str = Field(description="Internal service name.")
    status: Literal["ok"] = Field(description="Request status.")
    source: str = Field(description="Underlying adapter/provider.")
    exchange: str = Field(description="Normalized exchange identifier.")
    market_type: str = Field(description="Market category used for symbol resolution.")
    symbol: str = Field(description="Unified market symbol.")
    resolved_symbol: str = Field(description="Exchange-native resolved symbol.")
    timestamp: int | None = Field(description="Exchange timestamp in milliseconds.")
    price: float | None = Field(description="Last traded or best available price.")
    bid: float | None = Field(description="Best bid if available.")
    ask: float | None = Field(description="Best ask if available.")
    volume_24h: float | None = Field(description="24h volume if available.")
    latency_ms: float = Field(description="Internal adapter latency in milliseconds.")


class OrderBookResponse(BaseModel):
    service: str = Field(description="Internal service name.")
    status: Literal["ok"] = Field(description="Request status.")
    source: str = Field(description="Underlying adapter/provider.")
    exchange: str = Field(description="Normalized exchange identifier.")
    market_type: str = Field(description="Market category used for symbol resolution.")
    symbol: str = Field(description="Unified market symbol.")
    resolved_symbol: str = Field(description="Exchange-native resolved symbol.")
    timestamp: int | None = Field(description="Exchange timestamp in milliseconds.")
    depth: int = Field(description="Number of levels requested.")
    bids: list[OrderBookLevel] = Field(description="Bid levels, highest first.")
    asks: list[OrderBookLevel] = Field(description="Ask levels, lowest first.")
    best_bid: float | None = Field(description="Top bid price if available.")
    best_ask: float | None = Field(description="Top ask price if available.")
    spread: float | None = Field(description="Best ask minus best bid if available.")
    latency_ms: float = Field(description="Internal adapter latency in milliseconds.")


class MarketSnapshotResponse(BaseModel):
    service: str = Field(description="Internal service name.")
    status: Literal["ok"] = Field(description="Request status.")
    source: str = Field(description="Underlying adapter/provider.")
    exchange: str = Field(description="Normalized exchange identifier.")
    market_type: str = Field(description="Market category used for symbol resolution.")
    symbol: str = Field(description="Unified market symbol.")
    resolved_symbol: str = Field(description="Exchange-native resolved symbol.")
    timestamp: int | None = Field(description="Primary exchange timestamp in milliseconds.")
    price: float | None = Field(description="Last traded or best available price.")
    bid: float | None = Field(description="Best bid if available.")
    ask: float | None = Field(description="Best ask if available.")
    spread: float | None = Field(description="Best ask minus best bid if available.")
    volume_24h: float | None = Field(description="24h volume if available.")
    best_bid_size: float | None = Field(description="Amount available at best bid.")
    best_ask_size: float | None = Field(description="Amount available at best ask.")
    depth: int = Field(description="Order book depth used for this snapshot.")
    latency_ms: float = Field(description="Internal adapter latency in milliseconds.")


class FundingRateResponse(BaseModel):
    service: str = Field(description="Internal service name.")
    status: Literal["ok"] = Field(description="Request status.")
    source: str = Field(description="Underlying adapter/provider.")
    exchange: str = Field(description="Normalized exchange identifier.")
    market_type: Literal["perpetual"] = Field(description="Funding applies to perpetual markets.")
    symbol: str = Field(description="Unified input symbol.")
    resolved_symbol: str = Field(description="Exchange-native resolved symbol.")
    timestamp: int | None = Field(description="Funding timestamp in milliseconds.")
    funding_rate: float | None = Field(description="Current or most recent funding rate.")
    next_funding_timestamp: int | None = Field(description="Next funding time in milliseconds.")
    mark_price: float | None = Field(description="Mark price if available.")
    index_price: float | None = Field(description="Index price if available.")
    interval: str | None = Field(description="Funding interval if the exchange exposes it.")
    latency_ms: float = Field(description="Internal adapter latency in milliseconds.")