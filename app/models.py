from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20))
    is_active: Mapped[bool] = mapped_column(default=True)


class ProductLine(Base):
    __tablename__ = "product_lines"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(default=True)


class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    line_id: Mapped[int] = mapped_column(ForeignKey("product_lines.id"))
    code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(default=True)


class Supplier(Base):
    __tablename__ = "suppliers"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(default=True)


class Machine(Base):
    __tablename__ = "machines"
    id: Mapped[int] = mapped_column(primary_key=True)
    line_id: Mapped[int] = mapped_column(ForeignKey("product_lines.id"))
    code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(default=True)


class RawMaterialReceipt(Base):
    __tablename__ = "raw_material_receipts"
    __table_args__ = (CheckConstraint("quantity_kg > 0"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"))
    material: Mapped[str] = mapped_column(String(100))
    quantity_kg: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    received_on: Mapped[date]
    # Empty for imported historical records
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))


class Batch(Base):
    __tablename__ = "batches"
    __table_args__ = (
        CheckConstraint("input_kg >= 0 AND output_kg >= 0 AND waste_kg >= 0"),
        CheckConstraint("output_kg + waste_kg <= input_kg"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    # Not unique: batch numbers were reused after a system reset
    batch_no: Mapped[str] = mapped_column(String(30), index=True)
    line_id: Mapped[int] = mapped_column(ForeignKey("product_lines.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    receipt_id: Mapped[int | None] = mapped_column(
        ForeignKey("raw_material_receipts.id")
    )
    production_date: Mapped[date]
    shift: Mapped[str] = mapped_column(String(10))
    input_kg: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    output_kg: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    waste_kg: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    status: Mapped[str] = mapped_column(String(20), default="Draft")
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))


class MachineReading(Base):
    __tablename__ = "machine_readings"
    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"))
    batch_id: Mapped[int | None] = mapped_column(ForeignKey("batches.id"))
    reading_time: Mapped[datetime]
    # Can be empty: some night shift readings are missing
    moisture_pct: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))


class QualityTest(Base):
    __tablename__ = "quality_tests"
    id: Mapped[int] = mapped_column(primary_key=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("batches.id"))
    tested_on: Mapped[date]
    entered_at: Mapped[datetime] = mapped_column(server_default=func.now())
    result: Mapped[str] = mapped_column(String(10))
    entered_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))


class Approval(Base):
    __tablename__ = "approvals"
    id: Mapped[int] = mapped_column(primary_key=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("batches.id"))
    decided_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    decision: Mapped[str] = mapped_column(String(10))
    reason: Mapped[str | None] = mapped_column(Text)
    decided_at: Mapped[datetime] = mapped_column(server_default=func.now())


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    table_name: Mapped[str] = mapped_column(String(50))
    record_id: Mapped[int]
    action: Mapped[str] = mapped_column(String(20))
    old_value: Mapped[str | None] = mapped_column(Text)
    new_value: Mapped[str | None] = mapped_column(Text)
    changed_at: Mapped[datetime] = mapped_column(server_default=func.now())


class ImportIssue(Base):
    __tablename__ = "import_issues"
    id: Mapped[int] = mapped_column(primary_key=True)
    file_name: Mapped[str] = mapped_column(String(200))
    row_number: Mapped[int]
    severity: Mapped[str] = mapped_column(String(10))
    reason: Mapped[str] = mapped_column(Text)
    imported_at: Mapped[datetime] = mapped_column(server_default=func.now())
