from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.enums import Role, UserStatus
from app.core.security import  hash_password, verify_password
from app.model.postsModel import Posts
from app.model.usersModel import Users
from app.schemas.userSchema import UserCreate, UserSelfUpdate



#check user
def authenticate_user(db: Session, username: str, password: str) -> Users:
    user = db.scalar(select(Users).where(Users.username == username.strip()))

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Wrong username or password",
        )

    valid = verify_password(password, user.password)
    if not valid:
        raise HTTPException(
            status_code=401,
            detail="Wrong username or password",
        )

    if user.status == UserStatus.PENDING:
        raise HTTPException(status_code=403, detail="Account is waiting for admin approval")
    if user.status != UserStatus.APPROVED:
        raise HTTPException(status_code=403, detail="Account was rejected")
    
    return user

# change status
def set_user_status(db: Session, user_id: int, status: UserStatus) -> Users:
    user = find_user_by_id(db, user_id)
    user.status = status

    db.commit()
    db.refresh(user)

    return user


# ------CRUD

def find_user_by_id(db: Session, user_id: int) -> Users:
    user = db.get(Users, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def get_all_users(db: Session, *, role: Role | None = None) -> list[Users]:
    stmt = select(Users).order_by(Users.id)

    if role is not None:
        stmt = stmt.where(Users.role == role)

    return list(db.scalars(stmt).all())


def create_user(
    db: Session,
    data: UserCreate,
    role: Role = Role.USER,
    status: UserStatus = UserStatus.PENDING,
) -> Users:
    if db.scalar(select(Users.id).where(Users.username == data.username).limit(1)):
        raise HTTPException(status_code=409, detail="Username already exists")

    user = Users(
        name=data.name,
        username=data.username,
        password=hash_password(data.password),
        role=role,
        status=status,
    )

    db.add(user)
    db.commit()
    db.refresh(user)
 
    return user


def update_user(db: Session, user_id: int, data: UserSelfUpdate) -> Users:
    user = find_user_by_id(db, user_id)

    values = data.model_dump(exclude_unset=True)
    
    if "password" in values:
        values["password"] = hash_password(values["password"])
    for field, value in values.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user


def delete_user(db: Session, user_id: int) -> None:
    user = find_user_by_id(db, user_id)

    if db.scalar(select(Posts.id).where(Posts.user_id == user_id).limit(1)):
        raise HTTPException(
            status_code=409,
            detail="User cannot be deleted while posts reference it",
        )
    
    db.delete(user)
    db.commit()