from abc import ABC, abstractmethod
from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation

from app.models import (
    Batch, Machine, MachineReading, Product, ProductLine,
    QualityTest, RawMaterialReceipt, Supplier,
)


class RowError(Exception):
    """The row is rejected. The message is the reason."""


def text_value(row, key, limit=100):
    value = (row.get(key) or "").strip()
    if not value or len(value) > limit:
        raise RowError(f"{key} is empty or too long")
    return value


def number(row, key):
    try:
        value = Decimal(text_value(row, key))
    except InvalidOperation:
        raise RowError(f"{key} is not a number")
    if not value.is_finite() or not 0 <= value <= 1000000:
        raise RowError(f"{key} must be between 0 and 1000000")
    return round(value, 2)


def day(row, key):
    try:
        value = date.fromisoformat(text_value(row, key))
    except ValueError:
        raise RowError(f"{key} must look like 2026-11-30")
    if value > date.today():
        raise RowError(f"{key} is in the future")
    return value


def lookup(repo, model, row, key):
    item = repo.by_code(model, text_value(row, key).upper())
    if item is None:
        raise RowError(f"unknown {key}")
    return item


class ImportStrategy(ABC):
    columns: tuple

    @abstractmethod
    def validate(self, row, repo):
        """Return (record, warnings) or raise RowError."""


class MaterialImport(ImportStrategy):
    columns = ("supplier_code", "material", "quantity_kg", "received_on")

    def validate(self, row, repo):
        values = dict(
            supplier_id=lookup(repo, Supplier, row, "supplier_code").id,
            material=text_value(row, "material"),
            quantity_kg=number(row, "quantity_kg"),
            received_on=day(row, "received_on"),
        )
        if values["quantity_kg"] <= 0:
            raise RowError("quantity_kg must be above zero")
        if repo.exists(RawMaterialReceipt, **values):
            raise RowError("duplicate receipt")
        return RawMaterialReceipt(**values), []


class BatchImport(ImportStrategy):
    columns = ("batch_no", "line_code", "product_code", "production_date",
               "shift", "input_kg", "output_kg", "waste_kg")

    def validate(self, row, repo):
        batch_no = text_value(row, "batch_no", 30).upper()
        line = lookup(repo, ProductLine, row, "line_code")
        product = lookup(repo, Product, row, "product_code")
        made_on = day(row, "production_date")
        shift = text_value(row, "shift").title()
        input_kg = number(row, "input_kg")
        output_kg = number(row, "output_kg")
        waste_kg = number(row, "waste_kg")
        if product.line_id != line.id:
            raise RowError("product does not belong to this line")
        if shift not in ("Day", "Night"):
            raise RowError("shift must be Day or Night")
        if output_kg + waste_kg > input_kg:
            raise RowError("output plus waste is more than input")
        if repo.exists(Batch, batch_no=batch_no, line_id=line.id,
                       production_date=made_on):
            raise RowError("duplicate batch for this line and date")
        warnings = []
        if repo.exists(Batch, batch_no=batch_no, line_id=line.id):
            warnings.append("batch number reused, kept as a separate batch")
        record = Batch(
            batch_no=batch_no, line_id=line.id, product_id=product.id,
            production_date=made_on, shift=shift, input_kg=input_kg,
            output_kg=output_kg, waste_kg=waste_kg, status="Historical",
        )
        return record, warnings


class MachineImport(ImportStrategy):
    columns = ("machine_code", "batch_no", "reading_time", "moisture_pct")

    def validate(self, row, repo):
        machine = lookup(repo, Machine, row, "machine_code")
        try:
            read_at = datetime.fromisoformat(text_value(row, "reading_time"))
        except ValueError:
            raise RowError("reading_time must look like 2026-11-30 14:00")
        batch_no = text_value(row, "batch_no", 30).upper()
        batch = repo.find_batch(batch_no, machine.line_id, read_at.date())
        if batch is None:
            raise RowError("no matching batch")
        moisture, warnings = None, []
        if (row.get("moisture_pct") or "").strip():
            moisture = number(row, "moisture_pct")
            if moisture > 100:
                raise RowError("moisture_pct cannot be above 100")
        else:
            night = read_at.hour >= 18 or read_at.hour < 6
            warnings.append(
                "moisture missing (night shift)" if night else "moisture missing"
            )
        if repo.exists(MachineReading, machine_id=machine.id, reading_time=read_at):
            raise RowError("duplicate reading")
        record = MachineReading(
            machine_id=machine.id, batch_id=batch.id,
            reading_time=read_at, moisture_pct=moisture,
        )
        return record, warnings


class QualityImport(ImportStrategy):
    columns = ("batch_no", "line_code", "tested_on", "entered_on", "result")

    def validate(self, row, repo):
        line = lookup(repo, ProductLine, row, "line_code")
        tested_on = day(row, "tested_on")
        entered_on = day(row, "entered_on")
        result = text_value(row, "result").title()
        if result not in ("Pass", "Fail"):
            raise RowError("result must be Pass or Fail")
        if entered_on < tested_on:
            raise RowError("entered_on is before tested_on")
        batch_no = text_value(row, "batch_no", 30).upper()
        batch = repo.find_batch(batch_no, line.id, tested_on)
        if batch is None:
            raise RowError("no matching batch")
        if repo.exists(QualityTest, batch_id=batch.id, tested_on=tested_on,
                       result=result):
            raise RowError("duplicate test result")
        warnings = []
        if entered_on > tested_on:
            late = (entered_on - tested_on).days
            warnings.append(f"result entered {late} day(s) late")
        record = QualityTest(
            batch_id=batch.id, tested_on=tested_on, result=result,
            entered_at=datetime.combine(entered_on, time()),
        )
        return record, warnings


STRATEGIES = {
    "material": MaterialImport(),
    "batches": BatchImport(),
    "machine": MachineImport(),
    "quality": QualityImport(),
}
