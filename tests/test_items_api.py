from pathlib import Path

from shop_management.api import create_app
from tests.client import ASGITestClient as TestClient


def test_post_item_returns_created_item(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))

    response = client.post(
        "/items",
        json={"name": "Tea", "price": "2.50", "quantity": 4},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert body["name"] == "Tea"
    assert body["price"] == 2.5
    assert body["quantity"] == 4


def test_post_item_with_duplicate_id_returns_conflict(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))

    item = {
        "id": "barcode-1",
        "name": "Tea",
        "price": "2.50",
        "quantity": 4
    }

    first_responce = client.post("/items", json=item)
    second_responce = client.post("/items", json=item)
    
    assert first_responce.status_code == 201
    assert second_responce.status_code == 409

def test_post_item_with_invalid_data_returns_bad_request(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))

    response = client.post(
        "/items",
        json={"name": " ", "price": "2.50", "quantity": 4},
    )

    assert response.status_code == 400

def test_get_items_lists_inventory(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))

    tea = client.post(
        "/items",
        json={"id": "tea", "name": "Tea", "price": "2.50", "quantity": 4},
    )
    coffee = client.post(
        "/items",
        json={"id": "coffee", "name": "Coffee", "price": "3.00", "quantity": 2},
    )

    response = client.get("/items")

    assert tea.status_code == 201
    assert coffee.status_code == 201
    assert response.status_code == 200
    assert {item["id"] for item in response.json()} == {"tea", "coffee"}


def test_get_items_filters_by_exact_quantity(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))

    client.post(
        "/items",
        json={"id": "tea", "name": "Tea", "price": "2.50", "quantity": 4},
    )
    client.post(
        "/items",
        json={"id": "coffee", "name": "Coffee", "price": "3.00", "quantity": 0},
    )

    response = client.get("/items", params={"quantity": 0})

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == ["coffee"]


def test_get_item_returns_item(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))
    client.post(
        "/items",
        json={"id": "tea", "name": "Tea", "price": "2.50", "quantity": 4},
    )

    response = client.get("/items/tea")

    assert response.status_code == 200
    assert response.json() == {
        "id": "tea",
        "name": "Tea",
        "price": 2.5,
        "quantity": 4,
    }


def test_get_missing_item_returns_not_found(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))

    response = client.get("/items/unknown")

    assert response.status_code == 404


def test_put_item_updates_existing_item(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))
    client.post(
        "/items",
        json={"id": "tea", "name": "Tea", "price": "2.50", "quantity": 4},
    )

    response = client.put(
        "/items/tea",
        json={"name": "Green tea", "price": "3.25", "quantity": 8},
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": "tea",
        "name": "Green tea",
        "price": 3.25,
        "quantity": 8,
    }


def test_put_missing_item_returns_not_found(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))

    response = client.put(
        "/items/unknown",
        json={"name": "Tea", "price": "2.50", "quantity": 4},
    )

    assert response.status_code == 404


def test_put_item_with_mismatched_id_returns_bad_request(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))
    client.post(
        "/items",
        json={"id": "tea", "name": "Tea", "price": "2.50", "quantity": 4},
    )

    response = client.put(
        "/items/tea",
        json={
            "id": "coffee",
            "name": "Coffee",
            "price": "3.00",
            "quantity": 2,
        },
    )

    assert response.status_code == 400


def test_delete_item_removes_existing_item(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))
    client.post(
        "/items",
        json={"id": "tea", "name": "Tea", "price": "2.50", "quantity": 4},
    )

    response = client.delete("/items/tea")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/items/tea").status_code == 404


def test_delete_missing_item_returns_not_found(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))

    response = client.delete("/items/unknown")

    assert response.status_code == 404