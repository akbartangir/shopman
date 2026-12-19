from decimal import Decimal
from pathlib import Path

import pytest

from shop_management.dao.items import create_item as insert_item
from shop_management.dao.items import get_item
from shop_management.database import init_db
from shop_management.schemas.transactions import (
    SaleItemCreate,
    TransactionCreate,
)
from shop_management.services.transactions import (
    InsufficientStockError,
    TransactionAlreadyCanceledError,
    cancel_transaction,
    create_transaction,
)


def _prepare_database(db_path: Path) -> None:
    init_db(str(db_path))
    insert_item(str(db_path), "tea", "Tea", 250, 5)


def test_create_transaction_records_sale_and_decrements_stock(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "shop.sqlite3"
    _prepare_database(db_path)

    transaction = create_transaction(
        str(db_path),
        TransactionCreate(
            items=[
                SaleItemCreate(
                    item_id="tea",
                    quantity=2,
                    sale_price=Decimal("2.25"),
                )
            ]
        ),
    )

    assert transaction.id > 0
    assert transaction.total_amount == Decimal("4.50")
    assert transaction.items[0].item_id == "tea"
    assert transaction.items[0].sale_price == Decimal("2.25")
    assert get_item(str(db_path), "tea") == ("tea", "Tea", 250, 3)


def test_create_transaction_rejects_insufficient_stock_without_partial_sale(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "shop.sqlite3"
    _prepare_database(db_path)

    with pytest.raises(InsufficientStockError):
        create_transaction(
            str(db_path),
            TransactionCreate(
                items=[
                    SaleItemCreate(
                        item_id="tea",
                        quantity=6,
                        sale_price=Decimal("2.25"),
                    )
                ]
            ),
        )

    assert get_item(str(db_path), "tea") == ("tea", "Tea", 250, 5)


def test_cancel_transaction_restores_stock(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    _prepare_database(db_path)
    transaction = create_transaction(
        str(db_path),
        TransactionCreate(
            items=[
                SaleItemCreate(
                    item_id="tea",
                    quantity=2,
                    sale_price=Decimal("2.25"),
                )
            ]
        ),
    )

    canceled = cancel_transaction(str(db_path), transaction.id)

    assert canceled.canceled is True
    assert get_item(str(db_path), "tea") == ("tea", "Tea", 250, 5)


def test_cancel_transaction_rejects_second_cancellation(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "shop.sqlite3"
    _prepare_database(db_path)
    transaction = create_transaction(
        str(db_path),
        TransactionCreate(
            items=[
                SaleItemCreate(
                    item_id="tea",
                    quantity=1,
                    sale_price=Decimal("2.25"),
                )
            ]
        ),
    )
    cancel_transaction(str(db_path), transaction.id)

    with pytest.raises(TransactionAlreadyCanceledError):
        cancel_transaction(str(db_path), transaction.id)
