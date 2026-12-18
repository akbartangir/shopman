from decimal import Decimal

import pytest
from pydantic import ValidationError

from shop_management.schemas.items import ItemCreate


def test_item_create_accepts_valid_item() -> None:
    item = ItemCreate(name="Tea", price=Decimal("2.50"), quantity=4)

    assert item.id is None
    assert item.name == "Tea"
    assert item.price == Decimal("2.50")
    assert item.quantity == 4

@pytest.mark.parametrize(
    "invalid_fields",
    [
        {"name": " "},
        {"price": Decimal("2.501")},
        {"price": Decimal("-0.01")},
        {"quantity": -1},
        {"id": ""},
    ],
)
def test_item_create_rejects_invalid_values(invalid_fields: dict[str, object]) -> None:
    item_data: dict[str, object] = {
        "name": "Tea",
        "price": Decimal("2.50"),
        "quantity": 4,
    }

    item_data.update(invalid_fields)

    with pytest.raises(ValidationError):
        ItemCreate.model_validate(item_data)