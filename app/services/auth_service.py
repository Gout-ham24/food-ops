from app.services.security import verify_password


class AuthService:
    def __init__(self, users):
        self.users = users

    def login(self, username: str, password: str):
        """Return the user if the details are correct, otherwise None."""
        user = self.users.find_by_username(username)
        if user is None or not user.is_active:
            return None
        if not verify_password(password, user.password_hash):
            return None
        return user
