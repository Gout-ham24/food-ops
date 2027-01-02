import csv
import io

from app.models import ImportIssue
from app.services.import_strategies import STRATEGIES, RowError


def import_csv(repo, kind, file_name, text):
    """Import good rows and record every rejected or flagged row."""
    strategy = STRATEGIES[kind]
    reader = csv.DictReader(io.StringIO(text))
    counts = {"imported": 0, "rejected": 0, "flagged": 0}

    def issue(row_number, severity, reason):
        repo.add(ImportIssue(file_name=file_name[:200], row_number=row_number,
                             severity=severity, reason=reason))

    missing = set(strategy.columns) - set(reader.fieldnames or [])
    if missing:
        counts["rejected"] = 1
        issue(1, "rejected", "missing columns: " + ", ".join(sorted(missing)))
        return counts

    # Row 1 is the header, so data starts at row 2
    for row_number, row in enumerate(reader, 2):
        try:
            record, warnings = strategy.validate(row, repo)
        except RowError as error:
            counts["rejected"] += 1
            issue(row_number, "rejected", str(error))
            continue
        repo.add(record)
        counts["imported"] += 1
        if warnings:
            counts["flagged"] += 1
        for warning in warnings:
            issue(row_number, "flagged", warning)
    return counts
