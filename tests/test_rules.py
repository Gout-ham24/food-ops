from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from app.services import quality_service, transaction_service
from app.services.security import hash_password, verify_password


class FakeRepo:
    def __init__(self, item=None):
        self.item, self.added = item, []

    def get(self, item_id):
        return self.item

    def latest_for(self, batch_id):
        return self.item

    def add(self, item):
        self.added.append(item)

    def save(self):
        pass


def submitted_batch():
    return SimpleNamespace(id=1, status="Submitted", created_by=1)


def test_password_hashing():
    stored = hash_password("secret123")
    assert verify_password("secret123", stored)
    assert not verify_password("wrong", stored)


def test_receipt_rejects_zero_quantity():
    supplier = SimpleNamespace(id=1, is_active=True)
    error = transaction_service.create_receipt(
        FakeRepo(), supplier, "Peas", Decimal("0"), date.today(), 1
    )
    assert "above zero" in error


def test_batch_rejects_impossible_weights():
    product = SimpleNamespace(id=1, line_id=1, is_active=True)
    error = transaction_service.create_batch(
        FakeRepo(), product, "B1", date.today(), "Day",
        Decimal("500"), Decimal("480"), Decimal("40"), None, 1,
    )
    assert "cannot be more than input" in error


def test_only_draft_can_be_submitted():
    assert transaction_service.submit_batch(FakeRepo(submitted_batch()), 1)


def test_rejection_needs_reason():
    error = quality_service.decide(
        FakeRepo(), FakeRepo(), submitted_batch(), "Rejected", " ", 2
    )
    assert error == "Rejection needs a reason"


def test_approval_needs_passing_test():
    failed = FakeRepo(SimpleNamespace(result="Fail"))
    error = quality_service.decide(
        FakeRepo(), failed, submitted_batch(), "Approved", "", 2
    )
    assert "must be Pass" in error


def test_approval_succeeds():
    batch, approvals = submitted_batch(), FakeRepo()
    passed = FakeRepo(SimpleNamespace(result="Pass"))
    assert quality_service.decide(approvals, passed, batch, "Approved", "", 2) is None
    assert batch.status == "Approved"
    assert len(approvals.added) == 1
