from app.models import User
from app.services.security import hash_password

ROLES = ("Admin", "Operator", "QC", "Supervisor")


def create_user(users, username, password, role):
    """Returns an error message, or None on success."""
    username = username.strip()
    if not 3 <= len(username) <= 50:
        return "Username must be 3 to 50 characters"
    if len(password) < 8:
        return "Password must be at least 8 characters"
    if role not in ROLES:
        return "Unknown role"
    if users.find_by_username(username):
        return "That username already exists"
    users.add(
        User(username=username, password_hash=hash_password(password), role=role)
    )
    return None
