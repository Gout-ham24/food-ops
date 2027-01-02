from pathlib import Path

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.database import SessionLocal
from app.repositories.user_repository import UserRepository
from app.services import audit  # noqa: F401  (switches the audit trail on)
from app.services.auth_service import AuthService

router = APIRouter()
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


def get_db():
    with SessionLocal() as db:
        yield db


def current_user(request: Request, db=Depends(get_db)):
    user_id = request.session.get("user_id")
    user = UserRepository(db).get(user_id) if user_id else None
    if user is None or not user.is_active:
        # Not logged in: send to the login page
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    # The audit trail needs to know who is making changes
    db.info["user_id"] = user.id
    return user


def require_role(*roles):
    def check(user=Depends(current_user)):
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Forbidden")
        return user

    return check


@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"error": None})


@router.post("/login")
def login(
    request: Request,
    username: str = Form(),
    password: str = Form(),
    db=Depends(get_db),
):
    user = AuthService(UserRepository(db)).login(username, password)
    if user is None:
        return templates.TemplateResponse(
            request,
            "login.html",
            {"error": "Wrong username or password"},
            status_code=401,
        )
    request.session.clear()
    request.session["user_id"] = user.id
    return RedirectResponse("/", status_code=303)


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)


@router.get("/")
def home(request: Request, user=Depends(current_user)):
    return templates.TemplateResponse(request, "home.html", {"user": user})


@router.get("/users")
def users_page(request: Request, user=Depends(require_role("Admin")), db=Depends(get_db)):
    users = UserRepository(db).list_all()
    return templates.TemplateResponse(request, "users.html", {"users": users})
