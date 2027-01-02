from decimal import Decimal

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select

from app.models import Approval
from app.repositories.batch_repository import BatchRepository
from app.repositories.user_repository import UserRepository
from app.services import correction_service as service
from app.web.auth import get_db, require_role, templates

router = APIRouter()
admin_only = require_role("Admin")
operator_only = require_role("Operator")


@router.post("/users/{user_id}")
def user_update(
    request: Request, user_id: int, role: str = Form(), active: str = Form(),
    user=Depends(admin_only), db=Depends(get_db),
):
    users = UserRepository(db)
    error = service.update_user(users, user.id, user_id, role, active == "yes")
    if error:
        return templates.TemplateResponse(
            request, "users.html",
            {"users": users.list_all(), "error": error}, status_code=400,
        )
    return RedirectResponse("/users", status_code=303)


def show_edit(request, db, batch, error=None):
    query = (
        select(Approval)
        .where(Approval.batch_id == batch.id, Approval.decision == "Rejected")
        .order_by(Approval.id.desc())
    )
    return templates.TemplateResponse(
        request, "batch_edit.html",
        {"b": batch, "rejection": db.scalars(query).first(), "error": error},
        status_code=400 if error else 200,
    )


@router.get("/batches/{batch_id}/edit")
def batch_edit_page(
    request: Request, batch_id: int,
    user=Depends(operator_only), db=Depends(get_db),
):
    batch = BatchRepository(db).get(batch_id)
    if batch is None or batch.status not in service.EDITABLE:
        raise HTTPException(status_code=404)
    return show_edit(request, db, batch)


@router.post("/batches/{batch_id}/edit")
def batch_edit(
    request: Request, batch_id: int, shift: str = Form(),
    input_kg: Decimal = Form(), output_kg: Decimal = Form(),
    waste_kg: Decimal = Form(),
    user=Depends(operator_only), db=Depends(get_db),
):
    repo = BatchRepository(db)
    batch = repo.get(batch_id)
    if batch is None:
        raise HTTPException(status_code=404)
    error = service.edit_batch(repo, batch, shift, input_kg, output_kg, waste_kg)
    if error:
        return show_edit(request, db, batch, error)
    return RedirectResponse("/batches", status_code=303)
