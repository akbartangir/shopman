from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

CustomerName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
CustomerPhone = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class CustomerCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: CustomerName
    email: EmailStr
    phone_number: CustomerPhone = Field(
        validation_alias="phoneNumber",
        serialization_alias="phoneNumber",
    )


class CustomerRead(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    name: str
    email: EmailStr
    phone_number: str = Field(
        validation_alias="phoneNumber",
        serialization_alias="phoneNumber",
    )
