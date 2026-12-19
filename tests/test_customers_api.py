from pathlib import Path

from shop_management.api import create_app
from tests.client import ASGITestClient as TestClient


def test_post_customer_returns_created_customer(tmp_path: Path) -> None:
    client = TestClient(create_app(str(tmp_path / "shop.sqlite3")))

    response = client.post(
        "/customers",
        json={
            "name": "Alex Doe",
            "email": "alex@example.com",
            "phoneNumber": "555-0100",
        },
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "name": "Alex Doe",
        "email": "alex@example.com",
        "phoneNumber": "555-0100",
    }


def test_post_customer_rejects_invalid_email(tmp_path: Path) -> None:
    client = TestClient(create_app(str(tmp_path / "shop.sqlite3")))

    response = client.post(
        "/customers",
        json={
            "name": "Alex Doe",
            "email": "invalid",
            "phoneNumber": "555-0100",
        },
    )

    assert response.status_code == 400


def test_get_customers_filters_by_name_and_email(tmp_path: Path) -> None:
    client = TestClient(create_app(str(tmp_path / "shop.sqlite3")))
    client.post(
        "/customers",
        json={
            "name": "Alex Doe",
            "email": "alex@example.com",
            "phoneNumber": "555-0100",
        },
    )
    client.post(
        "/customers",
        json={
            "name": "Sam Roe",
            "email": "sam@example.com",
            "phoneNumber": "555-0101",
        },
    )

    response = client.get(
        "/customers",
        params={"name": "alex", "email": "example.com"},
    )

    assert response.status_code == 200
    assert [customer["name"] for customer in response.json()] == ["Alex Doe"]


def test_get_customer_returns_customer_and_missing_is_404(
    tmp_path: Path,
) -> None:
    client = TestClient(create_app(str(tmp_path / "shop.sqlite3")))
    created = client.post(
        "/customers",
        json={
            "name": "Alex Doe",
            "email": "alex@example.com",
            "phoneNumber": "555-0100",
        },
    ).json()

    response = client.get(f"/customers/{created['id']}")
    missing_response = client.get("/customers/999")

    assert response.status_code == 200
    assert response.json() == created
    assert missing_response.status_code == 404


def test_put_customer_updates_existing_customer(tmp_path: Path) -> None:
    client = TestClient(create_app(str(tmp_path / "shop.sqlite3")))
    created = client.post(
        "/customers",
        json={
            "name": "Alex Doe",
            "email": "alex@example.com",
            "phoneNumber": "555-0100",
        },
    ).json()

    response = client.put(
        f"/customers/{created['id']}",
        json={
            "name": "Alex Smith",
            "email": "alex.smith@example.com",
            "phoneNumber": "555-0101",
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Alex Smith"
    assert response.json()["email"] == "alex.smith@example.com"
    assert response.json()["phoneNumber"] == "555-0101"


def test_put_missing_customer_returns_not_found(tmp_path: Path) -> None:
    client = TestClient(create_app(str(tmp_path / "shop.sqlite3")))

    response = client.put(
        "/customers/999",
        json={
            "name": "Alex Doe",
            "email": "alex@example.com",
            "phoneNumber": "555-0100",
        },
    )

    assert response.status_code == 404
