from fastapi import APIRouter, HTTPException, Query, Response, status

from shop_management.schemas.items import ItemCreate, ItemRead
from shop_management.services.items import (
    ItemAlreadyExistsError,
    ItemIdMismatchError,
    ItemNotFoundError,
)
from shop_management.services.items import create_item as create_item_service
from shop_management.services.items import delete_item as delete_item_service
from shop_management.services.items import get_item as get_item_service
from shop_management.services.items import list_items as list_items_service
from shop_management.services.items import update_item as update_item_service


def create_items_router(db_path: str) -> APIRouter:
    router = APIRouter(prefix="/items", tags=["items"])

    @router.post(
        "",
        response_model=ItemRead,
        status_code=status.HTTP_201_CREATED,
    )
    def add_item(item: ItemCreate) -> ItemRead:
        try:
            return create_item_service(db_path, item)
        except ItemAlreadyExistsError as error:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(error),
            ) from error
    
    @router.get("", response_model=list[ItemRead])
    def get_items(quantity: int | None = Query(default=None, ge=0)) -> list[ItemRead]:
        return list_items_service(db_path, quantity)

    @router.get("/{item_id}", response_model=ItemRead)
    def get_item(item_id: str) -> ItemRead:
        try:
            return get_item_service(db_path, item_id)
        except ItemNotFoundError as error:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            ) from error

    @router.put("/{item_id}", response_model=ItemRead)
    def update_item(item_id: str, item: ItemCreate) -> ItemRead:
        try:
            return update_item_service(db_path, item_id, item)
        except ItemNotFoundError as error:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            ) from error
        except ItemIdMismatchError as error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(error),
            ) from error

    @router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_item(item_id: str) -> Response:
        try:
            delete_item_service(db_path, item_id)
        except ItemNotFoundError as error:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            ) from error
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return router
