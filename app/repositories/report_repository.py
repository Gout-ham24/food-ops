from sqlalchemy import select

from app.models import Batch, ProductLine, QualityTest


class ReportRepository:
    def __init__(self, db):
        self.db = db

    def lines(self):
        return self.db.scalars(select(ProductLine).order_by(ProductLine.code)).all()

    def batches(self, start=None, end=None, line_id=None):
        query = select(Batch)
        if start:
            query = query.where(Batch.production_date >= start)
        if end:
            query = query.where(Batch.production_date <= end)
        if line_id:
            query = query.where(Batch.line_id == line_id)
        return self.db.scalars(query).all()

    def latest_results(self, batch_ids):
        """Latest test result for each batch that has been tested."""
        query = (
            select(QualityTest)
            .where(QualityTest.batch_id.in_(batch_ids))
            .order_by(QualityTest.tested_on, QualityTest.id)
        )
        return {t.batch_id: t.result for t in self.db.scalars(query)}
