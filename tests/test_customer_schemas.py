import pytest
from pydantic import ValidationError

from shop_management.schemas.customers import CustomerCreate


def test_customer_create_accepts_valid_customer() -> None:
    customer = CustomerCreate(
        name="  Alex Doe ",
        email="alex@example.com",
        phone_number=" 555-0100 ",
    )

    assert customer.name == "Alex Doe"
    assert str(customer.email) == "alex@example.com"
    assert customer.phone_number == "555-0100"


@pytest.mark.parametrize(
    "invalid_fields",
    [
        {"name": " "},
        {"email": "not-an-email"},
        {"phoneNumber": " "},
    ],
)
def test_customer_create_rejects_invalid_fields(
    invalid_fields: dict[str, object],
) -> None:
    customer_data: dict[str, object] = {
        "name": "Alex Doe",
        "email": "alex@example.com",
        "phoneNumber": "555-0100",
    }
    customer_data.update(invalid_fields)

    with pytest.raises(ValidationError):
        CustomerCreate.model_validate(customer_data)
