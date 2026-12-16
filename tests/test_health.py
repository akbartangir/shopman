from pathlib import Path

from fastapi.testclient import TestClient

from shop_management.api import create_app


def test_health_returns_ok(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    client = TestClient(create_app(str(db_path)))
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert db_path.exists()