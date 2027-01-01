from sqlalchemy import select

from app.repositories.base import BaseRepository


class MasterRepository(BaseRepository):
    """One repository for all master data tables."""

    def __init__(self, db, model):
        super().__init__(db)
        self.model = model

    def find_by_code(self, code: str):
        return self.db.scalar(select(self.model).where(self.model.code == code))

    def save(self):
        self.db.commit()
