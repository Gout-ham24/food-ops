import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Read settings from the .env file
load_dotenv()

engine = create_engine(os.environ["DATABASE_URL"], connect_args={"options": "-c timezone=Asia/Kolkata"})
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """All database tables will inherit from this class."""

