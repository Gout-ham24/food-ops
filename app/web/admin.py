from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.models import Machine, Product, ProductLine, Supplier
from app.repositories.master_repository import MasterRepository
from app.repositories.user_repository import UserRepository
from app.services.master_service import create_record, toggle_record
from app.services.user_service import ROLES, create_user
from app.web.auth import get_db, require_role, templates

router = APIRouter()
admin_only = require_role("Admin")

# url name: (table class, page title, needs a product line)
KINDS = {
    "lines": (ProductLine, "Product lines", False),
    "products": (Product, "Products", True),
    "suppliers": (Supplier, "Suppliers", False),
    "machines": (Machine, "Machines", True),
}


def show_master(request, db, kind, error=None):
    model, title, needs_line = KINDS[kind]
    lines = MasterRepository(db, ProductLine).list_all()
    return templates.TemplateResponse(
        request,
        "master.html",
        {
            "kind": kind,
            "title": title,
            "needs_line": needs_line,
            "items": MasterRepository(db, model).list_all(),
            "lines": lines,
            "line_names": {line.id: line.name for line in lines},
            "error": error,
        },
        status_code=400 if error else 200,
    )


def check_kind(kind):
    if kind not in KINDS:
        raise HTTPException(status_code=404)


@router.get("/master/{kind}")
def master_page(request: Request, kind: str, user=Depends(admin_only), db=Depends(get_db)):
    check_kind(kind)
    return show_master(request, db, kind)


@router.post("/master/{kind}")
def master_add(
    request: Request,
    kind: str,
    code: str = Form(),
    name: str = Form(),
    line_id: int | None = Form(None),
    user=Depends(admin_only),
    db=Depends(get_db),
):
    check_kind(kind)
    model, _, needs_line = KINDS[kind]
    line = MasterRepository(db, ProductLine).get(line_id) if line_id else None
    error = create_record(MasterRepository(db, model), code, name, line, needs_line)
    if error:
        return show_master(request, db, kind, error)
    return RedirectResponse(f"/master/{kind}", status_code=303)


@router.post("/master/{kind}/{item_id}/toggle")
def master_toggle(kind: str, item_id: int, user=Depends(admin_only), db=Depends(get_db)):
    check_kind(kind)
    toggle_record(MasterRepository(db, KINDS[kind][0]), item_id)
    return RedirectResponse(f"/master/{kind}", status_code=303)


@router.post("/users")
def user_add(
    request: Request,
    username: str = Form(),
    password: str = Form(),
    role: str = Form(),
    user=Depends(admin_only),
    db=Depends(get_db),
):
    users = UserRepository(db)
    error = create_user(users, username, password, role)
    if error:
        return templates.TemplateResponse(
            request,
            "users.html",
            {"users": users.list_all(), "roles": ROLES, "error": error},
            status_code=400,
        )
    return RedirectResponse("/users", status_code=303)
