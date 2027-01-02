from datetime import date

from app.models import Approval, QualityTest

RESULTS = ("Pass", "Fail")


def add_test(tests, batch, tested_on, result, user_id):
    """Returns an error message, or None on success."""
    if batch is None:
        return "Choose a batch"
    if result not in RESULTS:
        return "Result must be Pass or Fail"
    if tested_on > date.today():
        return "Test date cannot be in the future"
    if tested_on < batch.production_date:
        return "Test date cannot be before the production date"
    tests.add(
        QualityTest(
            batch_id=batch.id, tested_on=tested_on, result=result, entered_by=user_id
        )
    )
    return None


def decide(approvals, tests, batch, decision, reason, user_id):
    """Approve or reject a Submitted batch."""
    reason = reason.strip()
    if batch is None or batch.status != "Submitted":
        return "Only Submitted batches can be decided"
    if decision not in ("Approved", "Rejected"):
        return "Unknown decision"
    if batch.created_by == user_id:
        return "You cannot decide your own batch"
    if decision == "Rejected" and not reason:
        return "Rejection needs a reason"
    if decision == "Approved":
        test = tests.latest_for(batch.id)
        if test is None or test.result != "Pass":
            return "The latest quality test must be Pass before approval"
    batch.status = decision
    # add() commits the status change and the approval together
    approvals.add(
        Approval(
            batch_id=batch.id,
            decided_by=user_id,
            decision=decision,
            reason=reason or None,
        )
    )
    return None
