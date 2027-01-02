from types import SimpleNamespace

from app.services.audit_view import describe


def test_audit_entry_reads_like_a_sentence():
    log = SimpleNamespace(
        table_name="batches", record_id=5, action="update",
        old_value="status=Submitted", new_value="status=Approved",
    )
    title, changes = describe(log, {5: "T001"})
    assert title == "Approved batch T001"
    assert changes == [("Status", "Submitted", "Approved")]
