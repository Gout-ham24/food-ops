from sqlalchemy import select

from app.models import Batch
from app.repositories.base import BaseRepository


class BatchRepository(BaseRepository):
    model = Batch

    def exists(self, batch_no, line_id, production_date):
        query = select(Batch.id).where(
            Batch.batch_no == batch_no,
            Batch.line_id == line_id,
            Batch.production_date == production_date,
        )
        return self.db.scalar(query) is not None

    def save(self):
        self.db.commit()
