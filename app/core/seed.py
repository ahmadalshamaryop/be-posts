from pathlib import Path

from sqlalchemy.orm import Session
from app.model.usersModel import Users
from app.core.security import hash_password
from app.core.enums import Role, UserStatus
from app.core.config import settings


 
DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def seed_database(db: Session) -> None:
    existing_user = db.query(Users).filter(Users.username == "admin").first()

    if not existing_user:
        user = Users(
            name= settings.ADMIN_NAME,
            username=settings.USERNAME,
            password = hash_password(settings.PASSWORD),
            status= UserStatus.APPROVED,
            role = Role.ADMIN
         )
        db.add(user)
        db.commit()
        db.refresh(user)
        print("Created default user.")
    else:
        user = existing_user
        print("User already exists, skipping.")

 