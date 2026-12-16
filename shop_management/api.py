from fastapi import FastAPI

from shop_management.database import init_db
from shop_management.routers.health import router as health_router


def create_app(db_path: str) -> FastAPI:
    init_db(db_path)
    app = FastAPI(title="Shop Management")
    app.include_router(health_router)
    return app