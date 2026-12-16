"""Mock shop: a fake store for local development and tests.

It stands in for a real store (like Shopify) so agents and tests can look up
products and stock for free and offline (ADR 0012). The full adapter
interface comes later, in Phase 5.1; this is just enough to practise on.
"""

from datetime import UTC, datetime

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="OmniAgent-Commerce Mock Shop")

# Every stock answer says who gave it, so callers know it came from the fake shop.
SOURCE = "mock-shop"


class Product(BaseModel):
    """One item the shop sells. Price is in minor units (cents) plus a currency code."""

    sku: str
    name: str
    price_minor: int
    currency: str


class StockLevel(BaseModel):
    """How many of one item are in stock, when we checked, and who told us."""

    sku: str
    quantity: int
    as_of: datetime
    source: str


PRODUCTS: dict[str, Product] = {
    "SHOE-RED-42": Product(
        sku="SHOE-RED-42",
        name="Red running shoe, size 42",
        price_minor=8999,
        currency="USD",
    ),
    "SHOE-RED-43": Product(
        sku="SHOE-RED-43",
        name="Red running shoe, size 43",
        price_minor=8999,
        currency="USD",
    ),
    "BAG-BLK-01": Product(
        sku="BAG-BLK-01",
        name="Black canvas tote bag",
        price_minor=2500,
        currency="USD",
    ),
}

# How many of each item are on the shelf. Size 43 is sold out on purpose.
STOCK: dict[str, int] = {
    "SHOE-RED-42": 5,
    "SHOE-RED-43": 0,
    "BAG-BLK-01": 12,
}


@app.get("/health")
def health() -> dict[str, str]:
    """Tell callers the shop is alive."""
    return {"status": "ok"}


@app.get("/products")
def list_products() -> list[Product]:
    """Return every product the shop sells."""
    return list(PRODUCTS.values())


@app.get("/stock/{sku}")
def get_stock(sku: str) -> StockLevel:
    """Return how many of one item are in stock, or 404 if the shop doesn't sell it."""
    if sku not in STOCK:
        raise HTTPException(status_code=404, detail=f"Unknown SKU: {sku}")
    return StockLevel(sku=sku, quantity=STOCK[sku], as_of=datetime.now(UTC), source=SOURCE)
