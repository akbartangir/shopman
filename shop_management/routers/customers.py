from fastapi import APIRouter, HTTPException, Query, status

from shop_management.schemas.customers import CustomerCreate, CustomerRead
from shop_management.services.customers import CustomerNotFoundError
from shop_management.services.customers import (
    create_customer as create_customer_service,
)
from shop_management.services.customers import get_customer as get_customer_service
from shop_management.services.customers import list_customers as list_customers_service
from shop_management.services.customers import (
    update_customer as update_customer_service,
)


def create_customers_router(db_path: str) -> APIRouter:
    router = APIRouter(prefix="/customers", tags=["customers"])

    @router.post(
        "",
        response_model=CustomerRead,
        status_code=status.HTTP_201_CREATED,
    )
    def add_customer(customer: CustomerCreate) -> CustomerRead:
        return create_customer_service(db_path, customer)

    @router.get("", response_model=list[CustomerRead])
    def get_customers(
        name: str | None = Query(default=None, min_length=1),
        email: str | None = Query(default=None, min_length=1),
    ) -> list[CustomerRead]:
        return list_customers_service(db_path, name, email)

    @router.get("/{customer_id}", response_model=CustomerRead)
    def get_customer(customer_id: int) -> CustomerRead:
        try:
            return get_customer_service(db_path, customer_id)
        except CustomerNotFoundError as error:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            ) from error

    @router.put("/{customer_id}", response_model=CustomerRead)
    def update_customer(customer_id: int, customer: CustomerCreate) -> CustomerRead:
        try:
            return update_customer_service(db_path, customer_id, customer)
        except CustomerNotFoundError as error:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            ) from error

    return router
