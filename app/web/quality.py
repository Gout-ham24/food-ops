from datetime import date

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select

from app.models import Approval, AuditLog
from app.repositories.batch_repository import BatchRepository
from app.repositories.master_repository import MasterRepository
from app.repositories.quality_repository import QualityRepository
from app.repositories.user_repository import UserRepository
from app.services import quality_service as service
from app.services.audit_view import describe
from app.web.auth import get_db, require_role, templates

router = APIRouter()
qc_only = require_role("QC")
supervisor_only = require_role("Supervisor")


def show_quality(request, db, error=None):
    batches = BatchRepository(db).list_all()
    return templates.TemplateResponse(
        request,
        "quality.html",
        {
            "batches": batches,
            "numbers": {b.id: b.batch_no for b in batches},
            "tests": QualityRepository(db).list_all(),
            "error": error,
        },
        status_code=400 if error else 200,
    )


def show_approvals(request, db, error=None):
    pending = [b for b in BatchRepository(db).list_all() if b.status == "Submitted"]
    tests = QualityRepository(db)
    return templates.TemplateResponse(
        request,
        "approvals.html",
        {
            "items": [(b, tests.latest_for(b.id)) for b in pending],
            "error": error,
        },
        status_code=400 if error else 200,
    )


@router.get("/quality")
def quality_page(request: Request, user=Depends(qc_only), db=Depends(get_db)):
    return show_quality(request, db)


@router.post("/quality")
def quality_add(
    request: Request,
    batch_id: int = Form(),
    tested_on: date = Form(),
    result: str = Form(),
    user=Depends(qc_only),
    db=Depends(get_db),
):
    error = service.add_test(
        QualityRepository(db), BatchRepository(db).get(batch_id),
        tested_on, result, user.id,
    )
    if error:
        return show_quality(request, db, error)
    return RedirectResponse("/quality", status_code=303)


@router.get("/approvals")
def approvals_page(request: Request, user=Depends(supervisor_only), db=Depends(get_db)):
    return show_approvals(request, db)


@router.post("/approvals/{batch_id}")
def approval_decide(
    request: Request,
    batch_id: int,
    decision: str = Form(),
    reason: str = Form(""),
    user=Depends(supervisor_only),
    db=Depends(get_db),
):
    error = service.decide(
        MasterRepository(db, Approval), QualityRepository(db),
        BatchRepository(db).get(batch_id), decision, reason, user.id,
    )
    if error:
        return show_approvals(request, db, error)
    return RedirectResponse("/approvals", status_code=303)


@router.get("/audit")
def audit_page(request: Request, user=Depends(supervisor_only), db=Depends(get_db)):
    query = select(AuditLog).order_by(AuditLog.id.desc()).limit(200)
    names = {u.id: u.username for u in UserRepository(db).list_all()}
    numbers = {b.id: b.batch_no for b in BatchRepository(db).list_all()}
    events = []
    for log in db.scalars(query):
        title, changes = describe(log, numbers)
        events.append({"at": log.changed_at, "who": names.get(log.user_id),
                       "title": title, "changes": changes})
    return templates.TemplateResponse(request, "audit.html", {"events": events})
