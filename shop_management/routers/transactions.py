from fastapi import APIRouter, HTTPException, Query, status

from shop_management.schemas.transactions import TransactionCreate, TransactionRead
from shop_management.services.transactions import (
    CustomerNotFoundError,
    InsufficientStockError,
    ItemNotFoundError,
    TransactionAlreadyCanceledError,
    TransactionNotFoundError,
)
from shop_management.services.transactions import (
    cancel_transaction as cancel_transaction_service,
)
from shop_management.services.transactions import (
    create_transaction as create_transaction_service,
)
from shop_management.services.transactions import (
    get_transaction as get_transaction_service,
)
from shop_management.services.transactions import (
    list_transactions as list_transactions_service,
)


def create_transactions_router(db_path: str) -> APIRouter:
    router = APIRouter(prefix="/transactions", tags=["transactions"])

    @router.post(
        "",
        response_model=TransactionRead,
        status_code=status.HTTP_201_CREATED,
    )
    def add_transaction(transaction: TransactionCreate) -> TransactionRead:
        try:
            return create_transaction_service(db_path, transaction)
        except (ItemNotFoundError, CustomerNotFoundError) as error:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            ) from error
        except InsufficientStockError as error:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(error),
            ) from error

    @router.get("", response_model=list[TransactionRead])
    def get_transactions(
        canceled: bool | None = Query(default=None),
    ) -> list[TransactionRead]:
        return list_transactions_service(db_path, canceled)

    @router.get("/{transaction_id}", response_model=TransactionRead)
    def get_transaction(transaction_id: int) -> TransactionRead:
        try:
            return get_transaction_service(db_path, transaction_id)
        except TransactionNotFoundError as error:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            ) from error

    @router.post(
        "/{transaction_id}/cancellation",
        response_model=TransactionRead,
    )
    def cancel_transaction(transaction_id: int) -> TransactionRead:
        try:
            return cancel_transaction_service(db_path, transaction_id)
        except TransactionNotFoundError as error:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            ) from error
        except TransactionAlreadyCanceledError as error:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(error),
            ) from error

    return router
