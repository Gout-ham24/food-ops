from app.services.report_service import build_report


def summary(repo):
    """Numbers shown on the dashboard. Uses the same rules as the reports."""
    batches = repo.batches()
    results = repo.latest_results([b.id for b in batches])
    rows = build_report(repo.lines(), batches, results)
    total = rows[-1]
    return {
        "pending": sum(1 for b in batches if b.status == "Submitted"),
        "yield_pct": total[5],
        "wastage_pct": total[6],
        "rejection_pct": total[9],
        "bars": [(row[0], row[5]) for row in rows[:-1] if row[5] != "n/a"],
    }
