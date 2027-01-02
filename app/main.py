import os

from fastapi import FastAPI
from sqlalchemy import text
from starlette.middleware.sessions import SessionMiddleware

from app.database import engine
from app.web import admin, auth, imports, quality, reports, transactions

app = FastAPI(title="Food Plant Operations")
# Keeps the user logged in using a signed cookie
app.add_middleware(SessionMiddleware, secret_key=os.environ["SECRET_KEY"])
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(transactions.router)
app.include_router(quality.router)
app.include_router(imports.router)
app.include_router(reports.router)


@app.get("/health")
def health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
