import sqlite3
from contextlib import closing


def init_db(db_path: str) -> None:
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("pragma foreign_keys = on")
        connection.executescript(
            """
            create table if not exists items (
                id text primary key,
                name text not null,
                price_cents integer not null check (price_cents >= 0),
                quantity integer not null check (quantity >= 0)
            );

            create table if not exists customers (
                id integer primary key autoincrement,
                name text not null,
                email text not null,
                phone_number text not null
            );

            create table if not exists transactions (
                id integer primary key autoincrement,
                customer_id integer references customers(id) on delete set null,
                total_amount_cents integer not null check (total_amount_cents >= 0),
                canceled integer not null default 0 check (canceled in (0, 1)),
                created_at text not null default current_timestamp
            );

            create table if not exists transaction_items (
                id integer primary key autoincrement,
                transaction_id integer not null references transactions(id) on delete cascade,
                item_id text not null,
                quantity integer not null check (quantity > 0),
                sale_price_cents integer not null check (sale_price_cents >= 0)
            );
            """
        )
