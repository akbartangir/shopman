from fastapi import FastAPI

from shop_management.routers.health import router as health_router


def create_app() -> FastAPI:
    app = FastAPI(title="Shop Management")
    app.include_router(health_router)
    return app