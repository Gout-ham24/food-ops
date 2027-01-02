from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.database import Base
from app.models import (
    Approval, AuditLog, Batch, Machine, Product, ProductLine,
    RawMaterialReceipt, Supplier,
)
from app.repositories.batch_repository import BatchRepository
from app.repositories.import_repository import ImportRepository
from app.repositories.master_repository import MasterRepository
from app.repositories.quality_repository import QualityRepository
from app.repositories.user_repository import UserRepository
from app.services import audit  # noqa: F401
from app.services import quality_service, transaction_service
from app.services.auth_service import AuthService
from app.services.import_service import import_csv
from app.services.master_service import create_record, toggle_record
from app.services.report_service import build_report, to_pdf
from app.services.user_service import create_user

TODAY = date.today()
TOMORROW = TODAY + timedelta(days=1)


@pytest.fixture
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def add_master(db):
    lines = MasterRepository(db, ProductLine)
    for n in (1, 2, 3):
        create_record(lines, f"L{n}", f"Line {n}")
        line = lines.find_by_code(f"L{n}")
        create_record(MasterRepository(db, Product), f"P{n}", "Product", line, True)
        create_record(MasterRepository(db, Machine), f"M{n}", "Machine", line, True)
    create_record(MasterRepository(db, Supplier), "S1", "Marina Farms")


def test_users_and_login(db):
    users = UserRepository(db)
    assert create_user(users, "qc1", "password1", "QC") is None
    assert create_user(users, "qc1", "password1", "QC")
    assert create_user(users, "ab", "password1", "QC")
    assert create_user(users, "abc", "short", "QC")
    assert create_user(users, "abc", "password1", "Boss")
    auth = AuthService(users)
    assert auth.login("qc1", "password1").role == "QC"
    assert auth.login("qc1", "wrong") is None
    assert auth.login("nobody", "password1") is None


def test_master_data(db):
    lines = MasterRepository(db, ProductLine)
    assert create_record(lines, "l1", "Vegetables") is None
    assert "already exists" in create_record(lines, "L1", "Again")
    assert create_record(lines, "", "Name")
    assert create_record(lines, "X" * 21, "Name")
    assert create_record(MasterRepository(db, Product), "P1", "Peas", None, True)
    item = lines.find_by_code("L1")
    toggle_record(lines, item.id)
    assert lines.get(item.id).is_active is False


def test_audit_trail(db):
    db.info["user_id"] = 1
    create_user(UserRepository(db), "admin", "password1", "Admin")
    lines = MasterRepository(db, ProductLine)
    create_record(lines, "L1", "Vegetables")
    toggle_record(lines, lines.find_by_code("L1").id)
    logs = db.scalars(select(AuditLog).order_by(AuditLog.id)).all()
    assert [log.action for log in logs] == ["create", "create", "update"]
    assert "password_hash=***" in logs[0].new_value
    assert "is_active=True" in logs[2].old_value


def test_sample_files_import(db):
    add_master(db)
    files = [
        ("material", "raw_material.csv", (3, 2, 0)),
        ("batches", "batches.csv", (4, 3, 1)),
        ("machine", "machine.csv", (5, 2, 2)),
        ("quality", "quality.csv", (4, 2, 1)),
    ]
    folder = Path(__file__).parent.parent / "data"
    for kind, name, expected in files:
        text = (folder / name).read_text(encoding="utf-8-sig")
        counts = import_csv(ImportRepository(db), kind, name, text)
        assert tuple(counts.values()) == expected, name
        assert import_csv(ImportRepository(db), kind, name, text)["imported"] == 0


def test_transactions_and_quality(db):
    add_master(db)
    receipts = MasterRepository(db, RawMaterialReceipt)
    supplier = MasterRepository(db, Supplier).find_by_code("S1")

    def receipt(who, material, on_date):
        return transaction_service.create_receipt(
            receipts, who, material, Decimal("10"), on_date, 1
        )

    assert receipt(supplier, "Peas", TODAY) is None
    assert receipt(None, "Peas", TODAY)
    assert receipt(supplier, "", TODAY)
    assert receipt(supplier, "Peas", TOMORROW)

    batches = BatchRepository(db)
    product = MasterRepository(db, Product).find_by_code("P1")

    def batch(number="B1", shift="Day", on_date=TODAY, item=product, kg="100"):
        return transaction_service.create_batch(
            batches, item, number, on_date, shift,
            Decimal(kg), Decimal("90"), Decimal("5"), None, 1,
        )

    assert batch() is None
    assert "already used" in batch()
    assert batch(item=None)
    assert batch(number="")
    assert batch(shift="Evening")
    assert batch(on_date=TOMORROW)
    assert batch(kg="-1")

    made = batches.list_all()[0]
    assert transaction_service.submit_batch(batches, made.id) is None

    tests = QualityRepository(db)
    assert quality_service.add_test(tests, None, TODAY, "Pass", 2)
    assert quality_service.add_test(tests, made, TODAY, "Maybe", 2)
    assert quality_service.add_test(tests, made, TOMORROW, "Pass", 2)
    assert quality_service.add_test(tests, made, TODAY - timedelta(days=1), "Pass", 2)
    assert quality_service.add_test(tests, made, TODAY, "Pass", 2) is None

    approvals = MasterRepository(db, Approval)
    assert quality_service.decide(approvals, tests, made, "Hold", "", 3)
    assert quality_service.decide(approvals, tests, made, "Approved", "", 1)
    assert quality_service.decide(approvals, tests, made, "Approved", "", 3) is None
    assert db.get(Batch, made.id).status == "Approved"


def test_pdf_export():
    rows = build_report([], [], {})
    assert to_pdf(rows, "All dates").startswith(b"%PDF")
