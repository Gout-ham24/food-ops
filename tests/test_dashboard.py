from app.services.dashboard_service import summary


class EmptyRepo:
    def batches(self):
        return []

    def latest_results(self, ids):
        return {}

    def lines(self):
        return []


def test_dashboard_with_no_data():
    stats = summary(EmptyRepo())
    assert stats["pending"] == 0
    assert stats["yield_pct"] == "n/a"
    assert stats["bars"] == []
