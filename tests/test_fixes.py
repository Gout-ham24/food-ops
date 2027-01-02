from decimal import Decimal
from types import SimpleNamespace

from app.services.auth_service import AuthService
from app.services.correction_service import edit_batch, update_user
from app.services.login_throttle import LoginThrottle
from app.services.security import hash_password


def test_lock_after_five_wrong_passwords():
    now = [1000.0]
    user = SimpleNamespace(password_hash=hash_password("password1"), is_active=True)
    users = SimpleNamespace(find_by_username=lambda name: user)
    auth = AuthService(users, LoginThrottle(clock=lambda: now[0]))
    for _ in range(5):
        assert auth.login("qc1", "wrong") is None
    assert auth.login("qc1", "password1") is None
    now[0] += 301
    assert auth.login("qc1", "password1") is user


def test_admin_cannot_change_own_account():
    user = SimpleNamespace(role="Admin", is_active=True)
    users = SimpleNamespace(get=lambda i: user, add=lambda u: None)
    assert update_user(users, 1, 1, "QC", True)
    assert update_user(users, 1, 2, "QC", False) is None
    assert (user.role, user.is_active) == ("QC", False)


def test_rejected_batch_returns_to_draft():
    batch = SimpleNamespace(status="Rejected")
    repo = SimpleNamespace(save=lambda: None)
    kg = [Decimal("100"), Decimal("90"), Decimal("5")]
    assert edit_batch(repo, batch, "Day", *kg) is None
    assert batch.status == "Draft"
    batch.status = "Approved"
    assert edit_batch(repo, batch, "Day", *kg)
