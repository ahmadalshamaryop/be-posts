from app.core.config import settings
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError
from pwdlib.hashers.argon2 import Argon2Hasher
from fastapi.security import HTTPBearer


SECRET_KEY =settings.JWT_SECRET_KEY    
ALGORITHM  = settings.JWT_ALGORITHM 
ACCESS_TOKEN_EXPIRE_MINUTES =  settings.ACCESS_TOKEN_EXPIRE_MINUTES 

password_hash = PasswordHash((Argon2Hasher(),))

oauth2_scheme = HTTPBearer()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    try:
        return password_hash.verify(password, hashed)
    except UnknownHashError: 
        return False


def create_access_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": str(user_id), "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> int:
    payload = jwt.decode(
        token, SECRET_KEY, algorithms=[ALGORITHM], options={"require": ["sub", "exp"]}
    )
    return int(payload["sub"])