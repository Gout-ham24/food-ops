from app.services.login_throttle import throttle as shared_throttle
from app.services.security import verify_password


class AuthService:
    def __init__(self, users, throttle=shared_throttle):
        self.users = users
        self.throttle = throttle

    def login(self, username: str, password: str):
        """Return the user if the details are correct, otherwise None."""
        user = self.users.find_by_username(username)
        if user is None or not user.is_active:
            return None
        if self.throttle.is_locked(username):
            return None
        if not verify_password(password, user.password_hash):
            self.throttle.fail(username)
            return None
        self.throttle.reset(username)
        return user
