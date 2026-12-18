import sqlite3
from contextlib import closing
from decimal import Decimal
from pathlib import Path

import pytest

from shop_management.database import init_db
from shop_management.schemas.items import ItemCreate
from shop_management.services.items import (
    ItemAlreadyExistsError,
    ItemNotFoundError,
    create_item,
    delete_item,
    update_item,
)


def test_create_item_generates_id_and_stores_price_in_cents(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))

    result = create_item(
        str(db_path),
        ItemCreate(name="Tea", price=Decimal("2.50"), quantity=4)
    )

    assert result.id
    assert result.name == "Tea"
    assert result.price == Decimal("2.50")
    assert result.quantity == 4

    with closing(sqlite3.connect(str(db_path))) as connection:
        row = connection.execute(
            "select price_cents from items where id = ?",
            (result.id,)
        ).fetchone()
    
    assert row == (250,)

def test_create_item_rejects_duplicate_custom_id(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))
    item = ItemCreate(id="barcode-1", name="Tea", price=Decimal("2.50"), quantity=4)
    create_item(str(db_path), item)

    with pytest.raises(ItemAlreadyExistsError):
        create_item(str(db_path), item)


def test_update_item_changes_saved_item(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))
    create_item(
        str(db_path),
        ItemCreate(id="tea", name="Tea", price=Decimal("2.50"), quantity=4),
    )

    updated = update_item(
        str(db_path),
        "tea",
        ItemCreate(name="Green tea", price=Decimal("3.25"), quantity=8),
    )

    assert updated.id == "tea"
    assert updated.name == "Green tea"
    assert updated.price == Decimal("3.25")
    assert updated.quantity == 8


def test_update_missing_item_raises_not_found(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))

    with pytest.raises(ItemNotFoundError):
        update_item(
            str(db_path),
            "missing",
            ItemCreate(name="Tea", price=Decimal("2.50"), quantity=4),
        )


def test_delete_item_removes_existing_item(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))
    create_item(
        str(db_path),
        ItemCreate(id="tea", name="Tea", price=Decimal("2.50"), quantity=4),
    )

    delete_item(str(db_path), "tea")

    with closing(sqlite3.connect(str(db_path))) as connection:
        row = connection.execute(
            "select id from items where id = ?",
            ("tea",),
        ).fetchone()

    assert row is None


def test_delete_missing_item_raises_not_found(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))

    with pytest.raises(ItemNotFoundError):
        delete_item(str(db_path), "missing")