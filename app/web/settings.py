from fastapi import APIRouter, Depends, Form, Request

from app.repositories.user_repository import UserRepository
from app.services.password_service import change_password
from app.web.auth import current_user, get_db, templates

router = APIRouter()


def show(request, error=None, done=False):
    return templates.TemplateResponse(
        request, "settings.html", {"error": error, "done": done},
        status_code=400 if error else 200,
    )


@router.get("/settings")
def settings_page(request: Request, user=Depends(current_user)):
    return show(request)


@router.post("/settings/password")
def password_change(
    request: Request,
    current: str = Form(),
    new: str = Form(),
    confirm: str = Form(),
    user=Depends(current_user),
    db=Depends(get_db),
):
    error = change_password(UserRepository(db), user, current, new, confirm)
    return show(request, error, done=error is None)
