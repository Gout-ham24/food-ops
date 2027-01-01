from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from app.models import Product, RawMaterialReceipt, Supplier
from app.repositories.batch_repository import BatchRepository
from app.repositories.master_repository import MasterRepository
from app.services import transaction_service as service
from app.web.auth import get_db, require_role, templates

router = APIRouter()
operator_only = require_role("Operator")


def show_receipts(request, db, error=None):
    suppliers = MasterRepository(db, Supplier).list_all()
    return templates.TemplateResponse(
        request,
        "receipts.html",
        {
            "items": MasterRepository(db, RawMaterialReceipt).list_all(),
            "suppliers": suppliers,
            "names": {s.id: s.name for s in suppliers},
            "error": error,
        },
        status_code=400 if error else 200,
    )


def show_batches(request, db, error=None):
    products = MasterRepository(db, Product).list_all()
    return templates.TemplateResponse(
        request,
        "batches.html",
        {
            "items": BatchRepository(db).list_all(),
            "products": products,
            "names": {p.id: p.name for p in products},
            "receipts": MasterRepository(db, RawMaterialReceipt).list_all(),
            "error": error,
        },
        status_code=400 if error else 200,
    )


@router.get("/receipts")
def receipts_page(request: Request, user=Depends(operator_only), db=Depends(get_db)):
    return show_receipts(request, db)


@router.post("/receipts")
def receipt_add(
    request: Request,
    supplier_id: int = Form(),
    material: str = Form(),
    quantity_kg: Decimal = Form(),
    received_on: date = Form(),
    user=Depends(operator_only),
    db=Depends(get_db),
):
    error = service.create_receipt(
        MasterRepository(db, RawMaterialReceipt),
        MasterRepository(db, Supplier).get(supplier_id),
        material, quantity_kg, received_on, user.id,
    )
    if error:
        return show_receipts(request, db, error)
    return RedirectResponse("/receipts", status_code=303)


@router.get("/batches")
def batches_page(request: Request, user=Depends(operator_only), db=Depends(get_db)):
    return show_batches(request, db)


@router.post("/batches")
def batch_add(
    request: Request,
    product_id: int = Form(),
    batch_no: str = Form(),
    production_date: date = Form(),
    shift: str = Form(),
    input_kg: Decimal = Form(),
    output_kg: Decimal = Form(),
    waste_kg: Decimal = Form(),
    receipt_id: int | None = Form(None),
    user=Depends(operator_only),
    db=Depends(get_db),
):
    receipt = None
    if receipt_id:
        receipt = MasterRepository(db, RawMaterialReceipt).get(receipt_id)
    error = service.create_batch(
        BatchRepository(db),
        MasterRepository(db, Product).get(product_id),
        batch_no, production_date, shift, input_kg, output_kg, waste_kg,
        receipt.id if receipt else None, user.id,
    )
    if error:
        return show_batches(request, db, error)
    return RedirectResponse("/batches", status_code=303)


@router.post("/batches/{batch_id}/submit")
def batch_submit(
    request: Request, batch_id: int, user=Depends(operator_only), db=Depends(get_db)
):
    error = service.submit_batch(BatchRepository(db), batch_id)
    if error:
        return show_batches(request, db, error)
    return RedirectResponse("/batches", status_code=303)
