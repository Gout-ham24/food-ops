from types import SimpleNamespace

from app.services.password_service import change_password
from app.services.security import hash_password, verify_password


def test_change_password():
    users = SimpleNamespace(add=lambda user: None)
    user = SimpleNamespace(password_hash=hash_password("oldpass12"))
    assert change_password(users, user, "wrong", "newpass12", "newpass12")
    assert change_password(users, user, "oldpass12", "short", "short")
    assert change_password(users, user, "oldpass12", "newpass12", "different")
    assert change_password(users, user, "oldpass12", "newpass12", "newpass12") is None
    assert verify_password("newpass12", user.password_hash)
