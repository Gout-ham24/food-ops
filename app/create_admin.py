from getpass import getpass

from app.database import SessionLocal
from app.models import User
from app.repositories.user_repository import UserRepository
from app.services.security import hash_password

username = input("Admin username: ").strip()
password = getpass("Password (at least 8 characters): ")

with SessionLocal() as db:
    users = UserRepository(db)
    if not username or len(password) < 8:
        print("Username is empty or password is too short")
    elif users.find_by_username(username):
        print("That username already exists")
    else:
        users.add(
            User(username=username, password_hash=hash_password(password), role="Admin")
        )
        print("Admin created")
