from sqlalchemy import event, inspect, insert
from sqlalchemy.orm import Session

from app.models import AuditLog


def _text(key, value):
    # Never copy password hashes into the audit trail
    return "***" if key == "password_hash" else str(value)


@event.listens_for(Session, "after_flush")
def record_changes(session, context):
    """Log every insert and update, in the same transaction as the change."""
    user_id = session.info.get("user_id")
    if user_id is None:
        return
    changes = [(obj, "create") for obj in session.new]
    changes += [(obj, "update") for obj in session.dirty]
    for obj, action in changes:
        if isinstance(obj, AuditLog):
            continue
        state = inspect(obj)
        old, new = [], []
        for column in state.mapper.column_attrs:
            key = column.key
            if action == "create":
                new.append(f"{key}={_text(key, state.dict.get(key))}")
                continue
            history = state.attrs[key].history
            if history.has_changes():
                before = history.deleted[0] if history.deleted else None
                old.append(f"{key}={_text(key, before)}")
                new.append(f"{key}={_text(key, state.dict.get(key))}")
        if new:
            session.connection().execute(
                insert(AuditLog.__table__).values(
                    user_id=user_id,
                    table_name=obj.__tablename__,
                    record_id=obj.id,
                    action=action,
                    old_value=", ".join(old) or None,
                    new_value=", ".join(new),
                )
            )
