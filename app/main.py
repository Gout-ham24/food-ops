from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine

app = FastAPI(title="Food Plant Operations")


@app.get("/health")
def health():
    # Ask the database a tiny question to check the connection
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
