from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    service: str = Field(description="Internal service name.")
    status: Literal["ok"] = Field(description="Health state of the server.")
    version: str = Field(description="Current server version.")
    mode: Literal["execute"] = Field(description="Primary MCP surface mode.")
    supported_tools: list[str] = Field(description="Tool names exposed by this server.")


class SupportedExchangesResponse(BaseModel):
    service: str = Field(description="Internal service name.")
    exchanges: list[str] = Field(description="All normalized exchange identifiers supported by code.")
    recommended_exchanges: list[str] = Field(
        description="Recommended exchange set for the hosted public deployment."
    )
    optional_exchanges: list[str] = Field(
        description="Supported exchanges that may be region-restricted in some cloud environments."
    )
    market_types: list[str] = Field(description="Supported market categories.")
    tools: list[str] = Field(description="Currently planned and exposed tool names.")