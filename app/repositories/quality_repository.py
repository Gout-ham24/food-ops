from sqlalchemy import select

from app.models import QualityTest
from app.repositories.base import BaseRepository


class QualityRepository(BaseRepository):
    model = QualityTest

    def latest_for(self, batch_id):
        query = (
            select(QualityTest)
            .where(QualityTest.batch_id == batch_id)
            .order_by(QualityTest.tested_on.desc(), QualityTest.id.desc())
        )
        return self.db.scalars(query).first()
