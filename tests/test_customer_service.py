import sqlite3
from pathlib import Path

import pytest

from shop_management.database import init_db
from shop_management.schemas.customers import CustomerCreate
from shop_management.services.customers import (
    CustomerNotFoundError,
    create_customer,
    update_customer,
)


def test_create_customer_returns_generated_id(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))

    customer = create_customer(
        str(db_path),
        CustomerCreate(
            name="Alex Doe",
            email="alex@example.com",
            phone_number="555-0100",
        ),
    )

    assert customer.id > 0
    assert customer.name == "Alex Doe"


def test_create_customer_fails_for_unavailable_database(tmp_path: Path) -> None:
    db_path = tmp_path / "missing-directory" / "shop.sqlite3"

    with pytest.raises(sqlite3.OperationalError):
        create_customer(
            str(db_path),
            CustomerCreate(
                name="Alex Doe",
                email="alex@example.com",
                phone_number="555-0100",
            ),
        )


def test_update_customer_changes_saved_customer(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))
    created = create_customer(
        str(db_path),
        CustomerCreate(
            name="Alex Doe",
            email="alex@example.com",
            phone_number="555-0100",
        ),
    )

    updated = update_customer(
        str(db_path),
        created.id,
        CustomerCreate(
            name="Alex Smith",
            email="alex.smith@example.com",
            phone_number="555-0101",
        ),
    )

    assert updated.id == created.id
    assert updated.name == "Alex Smith"
    assert str(updated.email) == "alex.smith@example.com"
    assert updated.phone_number == "555-0101"


def test_update_missing_customer_raises_not_found(tmp_path: Path) -> None:
    db_path = tmp_path / "shop.sqlite3"
    init_db(str(db_path))

    with pytest.raises(CustomerNotFoundError):
        update_customer(
            str(db_path),
            999,
            CustomerCreate(
                name="Alex Doe",
                email="alex@example.com",
                phone_number="555-0100",
            ),
        )
