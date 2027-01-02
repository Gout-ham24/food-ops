import re

SKIP = ("id", "password_hash")
NAMES = {
    "users": "user", "suppliers": "supplier", "products": "product",
    "machines": "machine", "product_lines": "product line",
    "raw_material_receipts": "raw material receipt",
}
VERBS = {"Submitted": "Submitted", "Approved": "Approved",
         "Rejected": "Rejected", "Draft": "Corrected"}


def parse(text):
    """Turn 'a=1, b=2' into a dictionary."""
    parts = re.split(r", (?=[a-z_]+=)", text or "")
    return dict(p.split("=", 1) for p in parts if "=" in p)


def label(key):
    return key.replace("_kg", " (kg)").replace("_", " ").capitalize()


def visible(key, value):
    return (key not in SKIP and value != "None"
            and not key.endswith(("_id", "_by", "_at")))


def describe(log, batch_numbers):
    """A readable title and the list of changes for one audit record."""
    old, new = parse(log.old_value), parse(log.new_value)
    table, created = log.table_name, log.action == "create"
    batch_id = int(new.get("batch_id", log.record_id))
    batch = f"batch {batch_numbers.get(batch_id, batch_id)}"
    if table == "batches" and not created:
        title = f"{VERBS.get(new.get('status'), 'Updated')} {batch}"
    elif table == "batches":
        title = f"Created {batch}"
    elif table == "approvals":
        title = f"Recorded the decision for {batch}"
    elif table == "quality_tests":
        title = f"Added a quality test for {batch}"
    else:
        name = new.get("name") or new.get("username") or f"#{log.record_id}"
        verb = "Added" if created else "Updated"
        title = f"{verb} {NAMES.get(table, table)} {name}"
    changes = [
        (label(k), None if created else old.get(k), v)
        for k, v in new.items() if visible(k, v)
    ]
    if "password_hash" in new and not created:
        changes.append(("Password", None, "changed"))
    return title, changes
