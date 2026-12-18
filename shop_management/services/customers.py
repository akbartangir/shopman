from shop_management.dao.customers import create_customer as insert_customer
from shop_management.dao.customers import get_customer as select_customer
from shop_management.dao.customers import list_customers as select_customers
from shop_management.dao.customers import update_customer as save_customer
from shop_management.schemas.customers import CustomerCreate, CustomerRead


class CustomerNotFoundError(Exception):
    pass


def _to_customer_read(
    row: tuple[int, str, str, str],
) -> CustomerRead:
    customer_id, name, email, phone_number = row
    return CustomerRead(
        id=customer_id,
        name=name,
        email=email,
        phone_number=phone_number,
    )


def create_customer(db_path: str, customer: CustomerCreate) -> CustomerRead:
    customer_id = insert_customer(
        db_path,
        customer.name,
        str(customer.email),
        customer.phone_number,
    )

    return CustomerRead(
        id=customer_id,
        name=customer.name,
        email=customer.email,
        phone_number=customer.phone_number,
    )


def list_customers(
    db_path: str,
    name: str | None = None,
    email: str | None = None,
) -> list[CustomerRead]:
    return [
        _to_customer_read(row)
        for row in select_customers(db_path, name, email)
    ]


def get_customer(db_path: str, customer_id: int) -> CustomerRead:
    row = select_customer(db_path, customer_id)
    if row is None:
        raise CustomerNotFoundError(f"Customer {customer_id} not found.")

    return _to_customer_read(row)


def update_customer(
    db_path: str,
    customer_id: int,
    customer: CustomerCreate,
) -> CustomerRead:
    updated = save_customer(
        db_path,
        customer_id,
        customer.name,
        str(customer.email),
        customer.phone_number,
    )
    if not updated:
        raise CustomerNotFoundError(f"Customer {customer_id} not found.")

    return CustomerRead(
        id=customer_id,
        name=customer.name,
        email=customer.email,
        phone_number=customer.phone_number,
    )
