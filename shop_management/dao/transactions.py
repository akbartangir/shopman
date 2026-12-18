import sqlite3
from contextlib import closing
from dataclasses import dataclass


@dataclass(frozen=True)
class TransactionItemRecord:
    item_id: str
    quantity: int
    sale_price_cents: int


@dataclass(frozen=True)
class TransactionRecord:
    id: int
    items: list[TransactionItemRecord]
    total_amount_cents: int
    customer_id: int | None
    canceled: bool


class SaleItemNotFoundError(Exception):
    pass


class InsufficientStockError(Exception):
    pass


class SaleCustomerNotFoundError(Exception):
    pass


class TransactionNotFoundError(Exception):
    pass


class TransactionAlreadyCanceledError(Exception):
    pass


def _read_transaction(
    connection: sqlite3.Connection,
    transaction_id: int,
) -> TransactionRecord | None:
    row = connection.execute(
        """
        select id, customer_id, total_amount_cents, canceled
        from transactions
        where id = ?
        """,
        (transaction_id,),
    ).fetchone()
    if row is None:
        return None

    item_rows = connection.execute(
        """
        select item_id, quantity, sale_price_cents
        from transaction_items
        where transaction_id = ?
        order by id
        """,
        (transaction_id,),
    ).fetchall()
    items = [
        TransactionItemRecord(
            item_id=str(item_row[0]),
            quantity=int(item_row[1]),
            sale_price_cents=int(item_row[2]),
        )
        for item_row in item_rows
    ]

    return TransactionRecord(
        id=int(row[0]),
        customer_id=int(row[1]) if row[1] is not None else None,
        total_amount_cents=int(row[2]),
        canceled=bool(row[3]),
        items=items,
    )


def create_transaction(
    db_path: str,
    customer_id: int | None,
    items: list[tuple[str, int, int]],
    total_amount_cents: int,
) -> TransactionRecord:
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("pragma foreign_keys = on")
        with connection:
            if customer_id is not None:
                customer = connection.execute(
                    "select id from customers where id = ?",
                    (customer_id,),
                ).fetchone()
                if customer is None:
                    raise SaleCustomerNotFoundError(
                        f"Customer {customer_id} not found."
                    )

            cursor = connection.execute(
                """
                insert into transactions(customer_id, total_amount_cents)
                values(?, ?)
                """,
                (customer_id, total_amount_cents),
            )
            transaction_id = cursor.lastrowid
            if transaction_id is None:
                raise RuntimeError("SQLite did not return the transaction ID.")

            for item_id, quantity, sale_price_cents in items:
                update = connection.execute(
                    """
                    update items
                    set quantity = quantity - ?
                    where id = ? and quantity >= ?
                    """,
                    (quantity, item_id, quantity),
                )
                if update.rowcount == 0:
                    item = connection.execute(
                        "select quantity from items where id = ?",
                        (item_id,),
                    ).fetchone()
                    if item is None:
                        raise SaleItemNotFoundError(
                            f"Item {item_id!r} not found."
                        )
                    raise InsufficientStockError(
                        f"Insufficient stock for item {item_id!r}."
                    )

                connection.execute(
                    """
                    insert into transaction_items(
                        transaction_id, item_id, quantity, sale_price_cents
                    )
                    values(?, ?, ?, ?)
                    """,
                    (transaction_id, item_id, quantity, sale_price_cents),
                )

            record = _read_transaction(connection, transaction_id)
            if record is None:
                raise RuntimeError("Created transaction could not be retrieved.")
            return record


def list_transactions(
    db_path: str,
    canceled: bool | None = None,
) -> list[TransactionRecord]:
    with closing(sqlite3.connect(db_path)) as connection:
        if canceled is None:
            rows = connection.execute(
                "select id from transactions order by id"
            ).fetchall()
        else:
            rows = connection.execute(
                "select id from transactions where canceled = ? order by id",
                (int(canceled),),
            ).fetchall()

        records: list[TransactionRecord] = []
        for row in rows:
            record = _read_transaction(connection, int(row[0]))
            if record is not None:
                records.append(record)

    return records


def get_transaction(
    db_path: str,
    transaction_id: int,
) -> TransactionRecord | None:
    with closing(sqlite3.connect(db_path)) as connection:
        return _read_transaction(connection, transaction_id)


def cancel_transaction(db_path: str, transaction_id: int) -> TransactionRecord:
    with closing(sqlite3.connect(db_path)) as connection, connection:
        cursor = connection.execute(
            """
            update transactions
            set canceled = 1
            where id = ? and canceled = 0
            """,
            (transaction_id,),
        )
        if cursor.rowcount == 0:
            row = connection.execute(
                "select canceled from transactions where id = ?",
                (transaction_id,),
            ).fetchone()
            if row is None:
                raise TransactionNotFoundError(
                    f"Transaction {transaction_id} not found."
                )
            raise TransactionAlreadyCanceledError(
                f"Transaction {transaction_id} is already canceled."
            )

        items = connection.execute(
            """
            select item_id, quantity
            from transaction_items
            where transaction_id = ?
            """,
            (transaction_id,),
        ).fetchall()
        for item_id, quantity in items:
            connection.execute(
                "update items set quantity = quantity + ? where id = ?",
                (int(quantity), str(item_id)),
            )

        record = _read_transaction(connection, transaction_id)
        if record is None:
            raise RuntimeError("Canceled transaction could not be retrieved.")
        return record
