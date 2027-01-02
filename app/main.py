import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from starlette.middleware.sessions import SessionMiddleware

from app.database import engine
from app.web import admin, auth, dashboard, imports, quality, reports, transactions

app = FastAPI(title="Food Plant Operations")
# Keeps the user logged in using a signed cookie
app.add_middleware(SessionMiddleware, secret_key=os.environ["SECRET_KEY"])
static_folder = Path(__file__).parent / "web" / "static"
app.mount("/static", StaticFiles(directory=static_folder), name="static")
for module in (auth, dashboard, admin, transactions, quality, imports, reports):
    app.include_router(module.router)


@app.get("/health")
def health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
