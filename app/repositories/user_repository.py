from sqlalchemy import select

from app.models import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    model = User

    def find_by_username(self, username: str):
        return self.db.scalar(select(User).where(User.username == username))
