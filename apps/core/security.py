from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from passlib.context import CryptContext
from jose import jwt
from .config import settings


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)




def create_access_token(subject: str | int, expires_delta: Optional[timedelta] = None, additional_claims: Optional[Dict[str, Any]] = None) -> str:
    to_encode = {}
    if additional_claims:
        to_encode.update(additional_claims)
        now = datetime.now(tz="UTC")
        expire = now + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
        to_encode.update({"exp": expire, "iat": now, "sub": str(subject)})
        encoded = jwt.encode(to_encode, settings.ACCESS_SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded


def create_refresh_token(subject: str | int, expires_delta: Optional[timedelta] = None, additional_claims: Optional[Dict[str, Any]] = None) -> str:
    to_encode = {}
    if additional_claims:
        to_encode.update(additional_claims)
        now = datetime.now(tz="UTC")
        expire = now + (expires_delta or timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES))
        to_encode.update({"exp": expire, "iat": now, "sub": str(subject)})
        encoded = jwt.encode(to_encode, settings.REFRESH_SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded

def decode_token(token: str, token_type: str) -> Dict[str, Any]:
    try:
        if(token_type == "access"):
            return jwt.decode(token, settings.ACCESS_SECRET_KEY, algorithms=[settings.ALGORITHM])
        else:
            return jwt.decode(token, settings.REFRESH_SECRET_KEY, algorithms=[settings.ALGORITHM])
    except Exception as e:
        raise