from decimal import Decimal

import pytest
from pydantic import ValidationError

from shop_management.schemas.transactions import TransactionCreate


def test_transaction_create_accepts_valid_sale() -> None:
    transaction = TransactionCreate.model_validate(
        {
            "items": [
                {"itemId": "tea", "quantity": 2, "salePrice": "2.50"},
            ],
            "customerId": 3,
        }
    )

    assert transaction.customer_id == 3
    assert transaction.items[0].item_id == "tea"
    assert transaction.items[0].sale_price == Decimal("2.50")


@pytest.mark.parametrize(
    "invalid_data",
    [
        {"items": []},
        {"items": [{"itemId": "tea", "quantity": 0, "salePrice": "2.50"}]},
        {"items": [{"itemId": "tea", "quantity": 1, "salePrice": "-0.01"}]},
        {"items": [{"itemId": "tea", "quantity": 1, "salePrice": "2.501"}]},
        {"items": [{"itemId": " ", "quantity": 1, "salePrice": "2.50"}]},
        {
            "items": [{"itemId": "tea", "quantity": 1, "salePrice": "2.50"}],
            "customerId": 0,
        },
    ],
)
def test_transaction_create_rejects_invalid_sale(
    invalid_data: dict[str, object],
) -> None:
    with pytest.raises(ValidationError):
        TransactionCreate.model_validate(invalid_data)
