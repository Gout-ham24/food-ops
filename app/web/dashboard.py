from fastapi import APIRouter, Depends, Request

from app.repositories.report_repository import ReportRepository
from app.services.dashboard_service import summary
from app.web.auth import current_user, get_db, templates

router = APIRouter()


@router.get("/")
def home(request: Request, user=Depends(current_user), db=Depends(get_db)):
    stats = None
    # Only managers see plant-wide numbers
    if user.role in ("Supervisor", "Admin"):
        stats = summary(ReportRepository(db))
    return templates.TemplateResponse(
        request, "home.html", {"user": user, "stats": stats}
    )
