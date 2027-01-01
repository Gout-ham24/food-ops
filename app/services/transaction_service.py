from datetime import date
from decimal import Decimal

from app.models import Batch, RawMaterialReceipt

SHIFTS = ("Day", "Night")
MAX_KG = Decimal("1000000")


def create_receipt(repo, supplier, material, quantity_kg, received_on, user_id):
    """Returns an error message, or None on success."""
    material = material.strip()
    quantity_kg = round(quantity_kg, 2)
    if supplier is None or not supplier.is_active:
        return "Choose an active supplier"
    if not 0 < len(material) <= 100:
        return "Material name must be 1 to 100 characters"
    if not 0 < quantity_kg <= MAX_KG:
        return "Quantity must be above zero and at most 1000000 kg"
    if received_on > date.today():
        return "Received date cannot be in the future"
    repo.add(
        RawMaterialReceipt(
            supplier_id=supplier.id,
            material=material,
            quantity_kg=quantity_kg,
            received_on=received_on,
            created_by=user_id,
        )
    )
    return None


def create_batch(repo, product, batch_no, production_date, shift,
                 input_kg, output_kg, waste_kg, receipt_id, user_id):
    """Returns an error message, or None on success."""
    batch_no = batch_no.strip().upper()
    input_kg, output_kg, waste_kg = (round(v, 2) for v in (input_kg, output_kg, waste_kg))
    if product is None or not product.is_active:
        return "Choose an active product"
    if not 0 < len(batch_no) <= 30:
        return "Batch number must be 1 to 30 characters"
    if shift not in SHIFTS:
        return "Shift must be Day or Night"
    if production_date > date.today():
        return "Production date cannot be in the future"
    if min(input_kg, output_kg, waste_kg) < 0 or input_kg > MAX_KG:
        return "Weights must be between 0 and 1000000 kg"
    if output_kg + waste_kg > input_kg:
        return "Output plus waste cannot be more than input"
    if repo.exists(batch_no, product.line_id, production_date):
        return "This batch number is already used on this line for that date"
    repo.add(
        Batch(
            batch_no=batch_no,
            line_id=product.line_id,
            product_id=product.id,
            receipt_id=receipt_id,
            production_date=production_date,
            shift=shift,
            input_kg=input_kg,
            output_kg=output_kg,
            waste_kg=waste_kg,
            status="Draft",
            created_by=user_id,
        )
    )
    return None


def submit_batch(repo, batch_id):
    """Only a Draft batch can be submitted."""
    batch = repo.get(batch_id)
    if batch is None or batch.status != "Draft":
        return "Only Draft batches can be submitted"
    batch.status = "Submitted"
    repo.save()
    return None
