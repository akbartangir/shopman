from decimal import Decimal

from shop_management.dao.transactions import (
    InsufficientStockError as DaoInsufficientStockError,
)
from shop_management.dao.transactions import (
    SaleCustomerNotFoundError,
    SaleItemNotFoundError,
    TransactionRecord,
)
from shop_management.dao.transactions import (
    TransactionAlreadyCanceledError as DaoTransactionAlreadyCanceledError,
)
from shop_management.dao.transactions import (
    TransactionNotFoundError as DaoTransactionNotFoundError,
)
from shop_management.dao.transactions import (
    cancel_transaction as mark_transaction_canceled,
)
from shop_management.dao.transactions import create_transaction as insert_transaction
from shop_management.dao.transactions import get_transaction as select_transaction
from shop_management.dao.transactions import list_transactions as select_transactions
from shop_management.schemas.transactions import (
    SaleItemRead,
    TransactionCreate,
    TransactionRead,
)


class ItemNotFoundError(Exception):
    pass


class CustomerNotFoundError(Exception):
    pass


class InsufficientStockError(Exception):
    pass


class TransactionNotFoundError(Exception):
    pass


class TransactionAlreadyCanceledError(Exception):
    pass


def _to_transaction_read(record: TransactionRecord) -> TransactionRead:
    return TransactionRead(
        id=record.id,
        items=[
            SaleItemRead(
                item_id=item.item_id,
                quantity=item.quantity,
                sale_price=Decimal(item.sale_price_cents) / Decimal(100),
            )
            for item in record.items
        ],
        total_amount=Decimal(record.total_amount_cents) / Decimal(100),
        customer_id=record.customer_id,
        canceled=record.canceled,
    )


def create_transaction(
    db_path: str,
    transaction: TransactionCreate,
) -> TransactionRead:
    items = [
        (
            item.item_id,
            item.quantity,
            int(item.sale_price * 100),
        )
        for item in transaction.items
    ]
    total_amount_cents = sum(
        quantity * sale_price_cents
        for _, quantity, sale_price_cents in items
    )

    try:
        record = insert_transaction(
            db_path,
            transaction.customer_id,
            items,
            total_amount_cents,
        )
    except SaleItemNotFoundError as error:
        raise ItemNotFoundError(str(error)) from error
    except SaleCustomerNotFoundError as error:
        raise CustomerNotFoundError(str(error)) from error
    except DaoInsufficientStockError as error:
        raise InsufficientStockError(str(error)) from error

    return _to_transaction_read(record)


def list_transactions(
    db_path: str,
    canceled: bool | None = None,
) -> list[TransactionRead]:
    return [
        _to_transaction_read(record)
        for record in select_transactions(db_path, canceled)
    ]


def get_transaction(db_path: str, transaction_id: int) -> TransactionRead:
    record = select_transaction(db_path, transaction_id)
    if record is None:
        raise TransactionNotFoundError(
            f"Transaction {transaction_id} not found."
        )
    return _to_transaction_read(record)


def cancel_transaction(db_path: str, transaction_id: int) -> TransactionRead:
    try:
        record = mark_transaction_canceled(db_path, transaction_id)
    except DaoTransactionNotFoundError as error:
        raise TransactionNotFoundError(str(error)) from error
    except DaoTransactionAlreadyCanceledError as error:
        raise TransactionAlreadyCanceledError(str(error)) from error

    return _to_transaction_read(record)
