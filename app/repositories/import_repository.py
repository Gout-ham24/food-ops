from sqlalchemy import select

from app.models import Batch


class ImportRepository:
    def __init__(self, db):
        self.db = db

    def by_code(self, model, code):
        return self.db.scalar(select(model).where(model.code == code))

    def exists(self, model, **filters):
        return self.db.scalars(select(model).filter_by(**filters)).first() is not None

    def find_batch(self, batch_no, line_id, on_date):
        """Newest batch with this number made on or before the date."""
        query = (
            select(Batch)
            .where(
                Batch.batch_no == batch_no,
                Batch.line_id == line_id,
                Batch.production_date <= on_date,
            )
            .order_by(Batch.production_date.desc())
        )
        return self.db.scalars(query).first()

    def add(self, item):
        self.db.add(item)
        self.db.commit()
