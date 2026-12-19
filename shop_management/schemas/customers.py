import re
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

CustomerName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
CustomerPhone = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
CustomerEmail = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3)]
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class CustomerCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: CustomerName
    email: CustomerEmail
    phone_number: CustomerPhone = Field(
        validation_alias="phoneNumber",
        serialization_alias="phoneNumber",
    )

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        if not EMAIL_PATTERN.fullmatch(value):
            raise ValueError("Invalid email address.")
        return value


class CustomerRead(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    name: str
    email: str
    phone_number: str = Field(
        validation_alias="phoneNumber",
        serialization_alias="phoneNumber",
    )
