from typing import Any
from pydantic import BaseModel, Field, HttpUrl


class ShoppingRequest(BaseModel):
    query: str = Field(..., min_length=5, examples=["Find a 32-inch 4K USB-C monitor under $350"])
    max_results: int = Field(default=5, ge=1, le=10)


class Requirements(BaseModel):
    category: str = "unknown"
    budget: float | None = None
    currency: str = "USD"
    must_have: list[str] = []
    preferences: list[str] = []


class Product(BaseModel):
    title: str
    url: HttpUrl | str
    price: float | None = None
    currency: str = "USD"
    summary: str = ""
    source: str = "web"
    score: float = 0.0
    evidence: list[str] = []


class ShoppingResponse(BaseModel):
    query: str
    requirements: Requirements
    products: list[Product]
    recommendation: str
    trace: list[str]
    raw: dict[str, Any] | None = None
