def create_record(repo, code, name, line=None, needs_line=False):
    """Add a master record. Returns an error message, or None on success."""
    code, name = code.strip().upper(), name.strip()
    if not code or not name:
        return "Code and name are required"
    if len(code) > 20 or len(name) > 100:
        return "Code or name is too long"
    if needs_line and (line is None or not line.is_active):
        return "Choose an active product line"
    if repo.find_by_code(code):
        return f"Code {code} already exists"
    values = {"code": code, "name": name}
    if needs_line:
        values["line_id"] = line.id
    repo.add(repo.model(**values))
    return None


def toggle_record(repo, item_id):
    """Deactivate or reactivate. Records are never deleted."""
    item = repo.get(item_id)
    if item:
        item.is_active = not item.is_active
        repo.save()
