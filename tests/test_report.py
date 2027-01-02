from decimal import Decimal
from types import SimpleNamespace

from app.services.report_service import build_report, to_csv


def batch(number, line_id, input_kg, output_kg, waste_kg, status="Historical"):
    return SimpleNamespace(
        id=number, line_id=line_id, status=status, input_kg=Decimal(input_kg),
        output_kg=Decimal(output_kg), waste_kg=Decimal(waste_kg),
    )


LINES = [SimpleNamespace(id=1, name="Vegetables")]
BATCHES = [
    batch(1, 1, 500, 450, 30),
    batch(2, 1, 800, 720, 50),
    batch(3, 1, 300, 255, 30),
    batch(4, 1, 600, 540, 35),
]
RESULTS = {1: "Pass", 2: "Pass", 3: "Fail", 4: "Pass"}


def test_totals_match_manual_calculation():
    total = build_report(LINES, BATCHES, RESULTS)[-1]
    # 1965 / 2200 = 89.32, 145 / 2200 = 6.59, 1 of 4 failed = 25
    assert total[5:] == ["89.32", "6.59", 4, 1, "25.00"]


def test_draft_batches_are_not_counted():
    draft = batch(9, 1, 100, 10, 10, status="Draft")
    assert build_report(LINES, [draft], {})[-1][1] == 0


def test_empty_report_exports():
    assert "TOTAL" in to_csv(build_report(LINES, [], {}))
