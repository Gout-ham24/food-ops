from sqlalchemy import select
from sqlalchemy.orm import Session


class BaseRepository:
    """Common database actions. Child classes set the model."""

    model = None

    def __init__(self, db: Session):
        self.db = db

    def get(self, item_id: int):
        return self.db.get(self.model, item_id)

    def add(self, item):
        self.db.add(item)
        self.db.commit()
        return item

    def list_all(self):
        return self.db.scalars(select(self.model).order_by(self.model.id)).all()
