import sqlite3
import uuid
from decimal import Decimal

from shop_management.dao.items import create_item as insert_item
from shop_management.dao.items import delete_item as remove_item
from shop_management.dao.items import get_item as select_item
from shop_management.dao.items import list_items as select_items
from shop_management.dao.items import update_item as save_item
from shop_management.schemas.items import ItemCreate, ItemRead


class ItemAlreadyExistsError(Exception):
    pass


class ItemNotFoundError(Exception):
    pass


class ItemIdMismatchError(Exception):
    pass


def create_item(db_path: str, item: ItemCreate) -> ItemRead:
    item_id = item.id if item.id is not None else uuid.uuid4().hex
    price_cents = int(item.price * 100)

    try:
        insert_item(db_path, item_id, item.name, price_cents, item.quantity)
    except sqlite3.IntegrityError as error:
        raise ItemAlreadyExistsError(f"item ID {item_id!r} already exists.") from error
    
    return ItemRead(
        id=item_id,
        name=item.name,
        price=item.price,
        quantity=item.quantity
    )

def list_items(db_path: str, quantity: int | None = None) -> list[ItemRead]:
    rows = select_items(db_path, quantity)
    
    return [
        ItemRead(
            id=item_id,
            name=name,
            price=Decimal(price_cents) / Decimal(100),
            quantity=item_quantity
        )
        for item_id, name, price_cents, item_quantity in rows
    ]


def get_item(db_path: str, item_id: str) -> ItemRead:
    row = select_item(db_path, item_id)
    if row is None:
        raise ItemNotFoundError(f"Item {item_id!r} not found.")

    found_id, name, price_cents, quantity = row
    return ItemRead(
        id=found_id,
        name=name,
        price=Decimal(price_cents) / Decimal(100),
        quantity=quantity,
    )


def update_item(db_path: str, item_id: str, item: ItemCreate) -> ItemRead:
    if item.id is not None and item.id != item_id:
        raise ItemIdMismatchError(
            "The item ID in the request body must match the URL item ID."
        )

    price_cents = int(item.price * 100)
    if not save_item(db_path, item_id, item.name, price_cents, item.quantity):
        raise ItemNotFoundError(f"Item {item_id!r} not found.")

    return ItemRead(
        id=item_id,
        name=item.name,
        price=item.price,
        quantity=item.quantity,
    )


def delete_item(db_path: str, item_id: str) -> None:
    if not remove_item(db_path, item_id):
        raise ItemNotFoundError(f"Item {item_id!r} not found.")