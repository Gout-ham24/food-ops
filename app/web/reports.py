from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from app.repositories.report_repository import ReportRepository
from app.services import report_service as service
from app.web.auth import get_db, require_role, templates

router = APIRouter()
supervisor_only = require_role("Supervisor")


def load(db, start, end, line_id):
    repo = ReportRepository(db)
    try:
        first = date.fromisoformat(start) if start else None
        last = date.fromisoformat(end) if end else None
        line = int(line_id) if line_id else None
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid filter")
    batches = repo.batches(first, last, line)
    results = repo.latest_results([b.id for b in batches])
    lines = repo.lines()
    return lines, service.build_report(lines, batches, results)


def download(content, media_type, file_name):
    headers = {"Content-Disposition": f'attachment; filename="{file_name}"'}
    return Response(content, media_type=media_type, headers=headers)


@router.get("/reports")
def reports_page(
    request: Request, start: str = "", end: str = "", line_id: str = "",
    user=Depends(supervisor_only), db=Depends(get_db),
):
    lines, rows = load(db, start, end, line_id)
    return templates.TemplateResponse(
        request, "reports.html",
        {"lines": lines, "rows": rows, "headers": service.HEADERS,
         "start": start, "end": end, "line_id": line_id,
         "query": request.url.query},
    )


@router.get("/reports.csv")
def reports_csv(
    start: str = "", end: str = "", line_id: str = "",
    user=Depends(supervisor_only), db=Depends(get_db),
):
    _, rows = load(db, start, end, line_id)
    return download(service.to_csv(rows), "text/csv", "report.csv")


@router.get("/reports.pdf")
def reports_pdf(
    start: str = "", end: str = "", line_id: str = "",
    user=Depends(supervisor_only), db=Depends(get_db),
):
    _, rows = load(db, start, end, line_id)
    period = f"Period: {start or 'beginning'} to {end or 'today'}"
    return download(service.to_pdf(rows, period), "application/pdf", "report.pdf")
