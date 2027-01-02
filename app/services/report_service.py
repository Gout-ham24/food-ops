import csv
import io
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table

# Only verified batches count towards yield and wastage
COUNTED = ("Approved", "Historical")

HEADERS = ["Line", "Batches", "Input kg", "Output kg", "Waste kg",
           "Yield %", "Wastage %", "Tested", "Failed", "Rejection %"]


def percent(part, whole):
    if not whole:
        return "n/a"
    return f"{Decimal(part) * 100 / Decimal(whole):.2f}"


def summarise(label, batches, results):
    counted = [b for b in batches if b.status in COUNTED]
    input_kg = sum((b.input_kg for b in counted), Decimal("0"))
    output_kg = sum((b.output_kg for b in counted), Decimal("0"))
    waste_kg = sum((b.waste_kg for b in counted), Decimal("0"))
    tested = [results[b.id] for b in batches if b.id in results]
    failed = tested.count("Fail")
    return [label, len(counted), input_kg, output_kg, waste_kg,
            percent(output_kg, input_kg), percent(waste_kg, input_kg),
            len(tested), failed, percent(failed, len(tested))]


def build_report(lines, batches, results):
    """One row per line that has batches, then a total row."""
    rows = []
    for line in lines:
        of_line = [b for b in batches if b.line_id == line.id]
        if of_line:
            rows.append(summarise(line.name, of_line, results))
    rows.append(summarise("TOTAL", batches, results))
    return rows


def to_csv(rows):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(HEADERS)
    writer.writerows(rows)
    return output.getvalue()


def to_pdf(rows, period):
    buffer = io.BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    table = Table([HEADERS] + [[str(value) for value in row] for row in rows])
    table.setStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey)])
    document.build([
        Paragraph("Production and Quality Report", styles["Title"]),
        Paragraph(period, styles["Normal"]),
        table,
    ])
    return buffer.getvalue()
