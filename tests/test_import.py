from types import SimpleNamespace

from app.services.import_service import import_csv


class FakeRepo:
    def __init__(self):
        self.added = []

    def by_code(self, model, code):
        return SimpleNamespace(id=1) if code == "S1" else None

    def exists(self, model, **filters):
        return False

    def add(self, item):
        self.added.append(item)


HEADER = "supplier_code,material,quantity_kg,received_on\n"


def run(rows):
    return import_csv(FakeRepo(), "material", "test.csv", HEADER + rows)


def test_good_row_is_imported():
    assert run("S1,Peas,10,2026-11-01")["imported"] == 1


def test_bad_rows_do_not_stop_import():
    counts = run("S9,Peas,10,2026-11-01\nS1,Peas,abc,2026-11-01\nS1,Peas,5,2026-11-01")
    assert counts == {"imported": 1, "rejected": 2, "flagged": 0}


def test_missing_columns_are_reported():
    counts = import_csv(FakeRepo(), "material", "x.csv", "wrong\n1")
    assert counts["rejected"] == 1
