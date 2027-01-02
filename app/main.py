import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from starlette.exceptions import HTTPException
from starlette.middleware.sessions import SessionMiddleware

from app.database import engine
from app.web import (
    admin, auth, corrections, dashboard, imports, quality, reports, settings, transactions,
)

app = FastAPI(title="Food Plant Operations")
# Keeps the user logged in using a signed cookie
app.add_middleware(SessionMiddleware, secret_key=os.environ["SECRET_KEY"])
static_folder = Path(__file__).parent / "web" / "static"
app.mount("/static", StaticFiles(directory=static_folder), name="static")
for module in (auth, dashboard, admin, transactions, quality, imports, reports, settings, corrections):
    app.include_router(module.router)

MESSAGES = {403: "You don't have access to this page", 404: "Page not found"}


@app.exception_handler(HTTPException)
async def friendly_errors(request: Request, error: HTTPException):
    if error.status_code not in MESSAGES:
        return await http_exception_handler(request, error)
    return auth.templates.TemplateResponse(
        request, "error.html",
        {"code": error.status_code, "message": MESSAGES[error.status_code]},
        status_code=error.status_code,
    )


@app.get("/health")
def health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}

