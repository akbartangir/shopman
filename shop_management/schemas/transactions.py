from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_serializer

ItemId = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class SaleItemCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    item_id: ItemId = Field(
        validation_alias="itemId",
        serialization_alias="itemId",
    )
    quantity: int = Field(gt=0)
    sale_price: Decimal = Field(
        validation_alias="salePrice",
        serialization_alias="salePrice",
        ge=0,
        decimal_places=2,
    )


class TransactionCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[SaleItemCreate] = Field(min_length=1)
    customer_id: int | None = Field(
        default=None,
        validation_alias="customerId",
        serialization_alias="customerId",
        gt=0,
    )


class SaleItemRead(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    item_id: str = Field(
        validation_alias="itemId",
        serialization_alias="itemId",
    )
    quantity: int
    sale_price: Decimal = Field(
        validation_alias="salePrice",
        serialization_alias="salePrice",
    )

    @field_serializer("sale_price", when_used="json")
    def serialize_sale_price(self, sale_price: Decimal) -> float:
        return float(sale_price)


class TransactionRead(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    items: list[SaleItemRead]
    total_amount: Decimal = Field(
        validation_alias="totalAmount",
        serialization_alias="totalAmount",
    )
    customer_id: int | None = Field(
        validation_alias="customerId",
        serialization_alias="customerId",
    )
    canceled: bool

    @field_serializer("total_amount", when_used="json")
    def serialize_total_amount(self, total_amount: Decimal) -> float:
        return float(total_amount)
