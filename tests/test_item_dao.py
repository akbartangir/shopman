import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from shop_management.dao.items import create_item
from shop_management.database import init_db


def test_create_item_saves_item(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))

    create_item(str(db_path), "barcode-1", "Tea", 250, 4)

    with closing(sqlite3.connect(str(db_path))) as connection:
        row = connection.execute(
            "select id, name, price_cents, quantity from items"
        ).fetchone()

    assert row == ("barcode-1", "Tea", 250, 4)

def test_create_item_rejects_duplicate_id(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))

    create_item(str(db_path), "barcode-1", "Tea", 250, 4)

    with pytest.raises(sqlite3.IntegrityError):
        create_item(str(db_path), "barcode-1", "Coffee", 300, 2)
