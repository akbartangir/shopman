import sqlite3
from contextlib import closing

CustomerRow = tuple[int, str, str, str]


def create_customer(
    db_path: str,
    name: str,
    email: str,
    phone_number: str,
) -> int:
    with closing(sqlite3.connect(db_path)) as connection:
        cursor = connection.execute(
            """
            insert into customers(name, email, phone_number)
            values(?, ?, ?)
            """,
            (name, email, phone_number),
        )
        connection.commit()

    if cursor.lastrowid is None:
        raise RuntimeError("SQLite did not return the new customer ID.")

    return cursor.lastrowid


def list_customers(
    db_path: str,
    name: str | None = None,
    email: str | None = None,
) -> list[CustomerRow]:
    conditions: list[str] = []
    parameters: list[str] = []

    if name is not None:
        conditions.append("name LIKE ? COLLATE NOCASE")
        parameters.append(f"%{name}%")
    if email is not None:
        conditions.append("email LIKE ? COLLATE NOCASE")
        parameters.append(f"%{email}%")

    query = "select id, name, email, phone_number from customers"
    if conditions:
        query += " where " + " and ".join(conditions)
    query += " order by id"

    with closing(sqlite3.connect(db_path)) as connection:
        rows = connection.execute(query, parameters).fetchall()

    return [
        (int(row[0]), str(row[1]), str(row[2]), str(row[3]))
        for row in rows
    ]


def get_customer(db_path: str, customer_id: int) -> CustomerRow | None:
    with closing(sqlite3.connect(db_path)) as connection:
        row = connection.execute(
            """
            select id, name, email, phone_number
            from customers
            where id = ?
            """,
            (customer_id,),
        ).fetchone()

    if row is None:
        return None

    return int(row[0]), str(row[1]), str(row[2]), str(row[3])


def update_customer(
    db_path: str,
    customer_id: int,
    name: str,
    email: str,
    phone_number: str,
) -> bool:
    with closing(sqlite3.connect(db_path)) as connection:
        cursor = connection.execute(
            """
            update customers
            set name = ?, email = ?, phone_number = ?
            where id = ?
            """,
            (name, email, phone_number, customer_id),
        )
        connection.commit()

    return cursor.rowcount > 0
