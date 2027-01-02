from app.database import SessionLocal
from app.models import Machine, Product, ProductLine, Supplier
from app.repositories.master_repository import MasterRepository


def get_or_add(db, model, code, **values):
    repo = MasterRepository(db, model)
    return repo.find_by_code(code) or repo.add(model(code=code, **values))


with SessionLocal() as db:
    names = ["Frozen Vegetables", "Frozen Snacks", "Frozen Seafood"]
    products = ["Green Peas", "Potato Fries", "Prawns"]
    for number, (line_name, product_name) in enumerate(zip(names, products), 1):
        line = get_or_add(db, ProductLine, f"L{number}", name=line_name)
        get_or_add(db, Product, f"P{number}", name=product_name, line_id=line.id)
        get_or_add(db, Machine, f"M{number}", name=f"Freezer {number}", line_id=line.id)
    get_or_add(db, Supplier, "S1", name="Marina Farms")
print("Master data ready")
