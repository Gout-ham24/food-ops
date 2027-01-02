from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from sqlalchemy import select

from app.models import ImportIssue
from app.repositories.import_repository import ImportRepository
from app.services.import_service import import_csv
from app.services.import_strategies import STRATEGIES
from app.web.auth import get_db, require_role, templates

router = APIRouter()
admin_only = require_role("Admin")


def show(request, db, message=None):
    query = select(ImportIssue).order_by(ImportIssue.id.desc()).limit(200)
    return templates.TemplateResponse(
        request, "import.html",
        {"issues": db.scalars(query).all(), "message": message},
    )


@router.get("/import")
def import_page(request: Request, user=Depends(admin_only), db=Depends(get_db)):
    return show(request, db)


@router.post("/import")
def import_upload(
    request: Request,
    kind: str = Form(),
    file: UploadFile = File(),
    user=Depends(admin_only),
    db=Depends(get_db),
):
    if kind not in STRATEGIES:
        raise HTTPException(status_code=400, detail="Unknown file type")
    data = file.file.read(1_000_001)
    if len(data) > 1_000_000:
        return show(request, db, "File is larger than 1 MB")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return show(request, db, "File is not a readable CSV")
    counts = import_csv(ImportRepository(db), kind, file.filename, text)
    message = ", ".join(f"{value} {key}" for key, value in counts.items())
    return show(request, db, message)
