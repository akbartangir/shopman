from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, field_serializer


class ItemCreate(BaseModel):
    id: str | None = Field(default=None, min_length=1)
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    price: Decimal = Field(ge=0, decimal_places=2)
    quantity: int = Field(ge=0)

class ItemRead(BaseModel):
    id: str
    name: str
    price: Decimal
    quantity: int

    @field_serializer("price", when_used="json")
    def serialize_price(self, price: Decimal) -> float:
        return float(price)