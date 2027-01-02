from app.services.security import hash_password, verify_password


def change_password(users, user, current, new, confirm):
    """Returns an error message, or None on success."""
    if not verify_password(current, user.password_hash):
        return "Current password is wrong"
    if len(new) < 8:
        return "New password must be at least 8 characters"
    if new != confirm:
        return "New passwords do not match"
    user.password_hash = hash_password(new)
    users.add(user)
    return None
