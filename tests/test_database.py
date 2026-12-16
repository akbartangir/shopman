import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from shop_management.database import init_db


def test_init_db_creates_tables_and_can_run_twice(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"

    init_db(str(db_path))
    init_db(str(db_path))

    with closing(sqlite3.connect(str(db_path))) as connection:
        rows = connection.execute(
            "select name from sqlite_master where type = 'table'"
        ).fetchall()

    table_names = {row[0] for row in rows}
    assert {
        "items",
        "customers",
        "transactions",
        "transaction_items",
    } <= table_names


def test_items_reject_negative_quantity(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))

    with (
        closing(sqlite3.connect(str(db_path))) as connection,
        pytest.raises(sqlite3.IntegrityError)
    ):
        connection.execute(
            """
            insert into items (id, name, price_cents, quantity)
            values (?, ?, ?, ?)
            """,
            ("barcode-1", "Tea", 250, -1),
        )
