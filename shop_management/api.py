from fastapi import FastAPI
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.requests import Request
from fastapi.responses import JSONResponse

from shop_management.database import init_db
from shop_management.routers.customers import create_customers_router
from shop_management.routers.health import router as health_router
from shop_management.routers.items import create_items_router
from shop_management.routers.transactions import create_transactions_router


def create_app(db_path: str) -> FastAPI:
    init_db(db_path)
    app = FastAPI(title="Shop Management")

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, error: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"detail": jsonable_encoder(error.errors())},
        )

    app.include_router(health_router)
    app.include_router(create_customers_router(db_path))
    app.include_router(create_items_router(db_path))
    app.include_router(create_transactions_router(db_path))
    return app