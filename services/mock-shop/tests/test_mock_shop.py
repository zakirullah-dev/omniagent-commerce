from fastapi.testclient import TestClient

from mock_shop.main import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_products_lists_every_item() -> None:
    response = client.get("/products")
    assert response.status_code == 200
    skus = [product["sku"] for product in response.json()]
    assert skus == ["SHOE-RED-42", "SHOE-RED-43", "BAG-BLK-01"]


def test_price_is_minor_units_with_currency() -> None:
    first = client.get("/products").json()[0]
    assert first["price_minor"] == 8999
    assert first["currency"] == "USD"


def test_stock_for_known_sku() -> None:
    response = client.get("/stock/SHOE-RED-42")
    assert response.status_code == 200
    body = response.json()
    assert body["sku"] == "SHOE-RED-42"
    assert body["quantity"] == 5
    assert body["source"] == "mock-shop"
    assert body["as_of"]


def test_stock_for_sold_out_sku_is_zero() -> None:
    response = client.get("/stock/SHOE-RED-43")
    assert response.status_code == 200
    assert response.json()["quantity"] == 0


def test_stock_for_unknown_sku_returns_404() -> None:
    response = client.get("/stock/NOT-A-REAL-SKU")
    assert response.status_code == 404
    assert response.json() == {"detail": "Unknown SKU: NOT-A-REAL-SKU"}
