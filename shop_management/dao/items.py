import sqlite3
from contextlib import closing


def create_item(db_path: str, item_id: str, name: str, price_cents: int, quantity: int) -> None:
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute(
            """
            insert into items(id, name, price_cents, quantity)
            values(?, ?, ?, ?)
            """,
            (item_id, name, price_cents, quantity),
        )
        connection.commit()

def list_items(db_path: str, quantity: int | None = None) -> list[tuple[str, str, int, int]]:
    with closing(sqlite3.connect(db_path)) as connection:
        if quantity is None:
            rows = connection.execute(
                """
                select id, name, price_cents, quantity
                from items
                order by id
                """
            ).fetchall()
        else:
            rows = connection.execute(
                """
                select id, name, price_cents, quantity
                from items
                where quantity = ?
                order by id
                """,
                (quantity,)
            ).fetchall()
    
    return [(str(row[0]), str(row[1]), int(row[2]), int(row[3])) for row in rows]


def get_item(db_path: str, item_id: str) -> tuple[str, str, int, int] | None:
    with closing(sqlite3.connect(db_path)) as connection:
        row = connection.execute(
            """
            select id, name, price_cents, quantity
            from items
            where id = ?
            """,
            (item_id,),
        ).fetchone()

    if row is None:
        return None

    return str(row[0]), str(row[1]), int(row[2]), int(row[3])


def update_item(
    db_path: str,
    item_id: str,
    name: str,
    price_cents: int,
    quantity: int,
) -> bool:
    with closing(sqlite3.connect(db_path)) as connection:
        cursor = connection.execute(
            """
            update items
            set name = ?, price_cents = ?, quantity = ?
            where id = ?
            """,
            (name, price_cents, quantity, item_id),
        )
        connection.commit()

    return cursor.rowcount > 0


def delete_item(db_path: str, item_id: str) -> bool:
    with closing(sqlite3.connect(db_path)) as connection:
        cursor = connection.execute(
            "delete from items where id = ?",
            (item_id,),
        )
        connection.commit()

    return cursor.rowcount > 0