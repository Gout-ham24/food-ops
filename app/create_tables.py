from app import models  # noqa: F401  (loads the table classes)
from app.database import Base, engine

# Creates only the tables that do not exist yet
Base.metadata.create_all(engine)
print(f"{len(Base.metadata.tables)} tables ready")
