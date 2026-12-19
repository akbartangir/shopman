import os

import uvicorn

from shop_management.api import create_app

db_path = os.environ.get(
    "DATABASE_PATH",
    os.environ.get("DATABASE", "shop.sqlite3"),
)
app = create_app(db_path)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run(app, host="127.0.0.1", port=port)
