from pathlib import Path

from shop_management.api import create_app
from tests.client import ASGITestClient as TestClient


def _client_with_item(tmp_path: Path, quantity: int = 5) -> TestClient:
    client = TestClient(create_app(str(tmp_path / "shop.sqlite3")))
    response = client.post(
        "/items",
        json={
            "id": "tea",
            "name": "Tea",
            "price": "2.50",
            "quantity": quantity,
        },
    )
    assert response.status_code == 201
    return client


def test_post_transaction_records_sale_and_reduces_stock(
    tmp_path: Path,
) -> None:
    client = _client_with_item(tmp_path)

    response = client.post(
        "/transactions",
        json={
            "items": [
                {"itemId": "tea", "quantity": 2, "salePrice": "2.25"},
            ],
        },
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "items": [{"itemId": "tea", "quantity": 2, "salePrice": 2.25}],
        "totalAmount": 4.5,
        "customerId": None,
        "canceled": False,
    }
    assert client.get("/items/tea").json()["quantity"] == 3


def test_post_transaction_accepts_customer_id(tmp_path: Path) -> None:
    client = _client_with_item(tmp_path)
    customer = client.post(
        "/customers",
        json={
            "name": "Alex Doe",
            "email": "alex@example.com",
            "phoneNumber": "555-0100",
        },
    ).json()

    response = client.post(
        "/transactions",
        json={
            "items": [{"itemId": "tea", "quantity": 1, "salePrice": "2.50"}],
            "customerId": customer["id"],
        },
    )

    assert response.status_code == 201
    assert response.json()["customerId"] == customer["id"]


def test_post_transaction_rejects_insufficient_stock_without_changing_stock(
    tmp_path: Path,
) -> None:
    client = _client_with_item(tmp_path, quantity=1)

    response = client.post(
        "/transactions",
        json={
            "items": [{"itemId": "tea", "quantity": 2, "salePrice": "2.50"}],
        },
    )

    assert response.status_code == 409
    assert client.get("/items/tea").json()["quantity"] == 1


def test_post_transaction_rejects_unknown_item_or_customer(
    tmp_path: Path,
) -> None:
    client = _client_with_item(tmp_path)

    missing_item_response = client.post(
        "/transactions",
        json={
            "items": [
                {"itemId": "coffee", "quantity": 1, "salePrice": "3.00"},
            ],
        },
    )
    missing_customer_response = client.post(
        "/transactions",
        json={
            "items": [{"itemId": "tea", "quantity": 1, "salePrice": "2.50"}],
            "customerId": 999,
        },
    )

    assert missing_item_response.status_code == 404
    assert missing_customer_response.status_code == 404
    assert client.get("/items/tea").json()["quantity"] == 5


def test_get_transactions_lists_filters_and_retrieves(
    tmp_path: Path,
) -> None:
    client = _client_with_item(tmp_path)
    first = client.post(
        "/transactions",
        json={
            "items": [{"itemId": "tea", "quantity": 1, "salePrice": "2.50"}],
        },
    ).json()
    second = client.post(
        "/transactions",
        json={
            "items": [{"itemId": "tea", "quantity": 1, "salePrice": "2.50"}],
        },
    ).json()
    client.post(f"/transactions/{first['id']}/cancellation")

    all_response = client.get("/transactions")
    canceled_response = client.get("/transactions", params={"canceled": "true"})
    active_response = client.get("/transactions", params={"canceled": "false"})
    detail_response = client.get(f"/transactions/{second['id']}")

    assert all_response.status_code == 200
    assert len(all_response.json()) == 2
    assert [row["id"] for row in canceled_response.json()] == [first["id"]]
    assert [row["id"] for row in active_response.json()] == [second["id"]]
    assert detail_response.json()["id"] == second["id"]


def test_get_missing_transaction_returns_not_found(tmp_path: Path) -> None:
    client = _client_with_item(tmp_path)

    response = client.get("/transactions/999")

    assert response.status_code == 404


def test_cancel_transaction_marks_canceled_restores_stock_and_conflicts_on_repeat(
    tmp_path: Path,
) -> None:
    client = _client_with_item(tmp_path)
    transaction = client.post(
        "/transactions",
        json={
            "items": [{"itemId": "tea", "quantity": 2, "salePrice": "2.25"}],
        },
    ).json()

    response = client.post(
        f"/transactions/{transaction['id']}/cancellation",
    )
    repeated_response = client.post(
        f"/transactions/{transaction['id']}/cancellation",
    )

    assert response.status_code == 200
    assert response.json()["canceled"] is True
    assert client.get("/items/tea").json()["quantity"] == 5
    assert repeated_response.status_code == 409


def test_cancel_missing_transaction_returns_not_found(tmp_path: Path) -> None:
    client = _client_with_item(tmp_path)

    response = client.post("/transactions/999/cancellation")

    assert response.status_code == 404
