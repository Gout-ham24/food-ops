from app.services.transaction_service import MAX_KG, SHIFTS
from app.services.user_service import ROLES

EDITABLE = ("Draft", "Rejected")


def update_user(users, actor_id, user_id, role, active):
    """Change a role or deactivate. Returns an error message, or None."""
    user = users.get(user_id)
    if user is None or role not in ROLES:
        return "Unknown user or role"
    if user_id == actor_id:
        return "You cannot change your own account"
    user.role, user.is_active = role, active
    users.add(user)
    return None


def edit_batch(repo, batch, shift, input_kg, output_kg, waste_kg):
    """Correct a Draft or Rejected batch. It goes back to Draft."""
    if batch is None or batch.status not in EDITABLE:
        return "Only Draft or Rejected batches can be edited"
    input_kg, output_kg, waste_kg = (round(v, 2) for v in (input_kg, output_kg, waste_kg))
    if shift not in SHIFTS:
        return "Shift must be Day or Night"
    if min(input_kg, output_kg, waste_kg) < 0 or input_kg > MAX_KG:
        return "Weights must be between 0 and 1000000 kg"
    if output_kg + waste_kg > input_kg:
        return "Output plus waste cannot be more than input"
    batch.shift, batch.input_kg = shift, input_kg
    batch.output_kg, batch.waste_kg = output_kg, waste_kg
    batch.status = "Draft"
    repo.save()
    return None
