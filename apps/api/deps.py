from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from ..db.session import get_db
from ..core.security import decode_token
from ..models.user import User


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")


async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    return _decode_user(token, db, "access")

async def get_current_user_from_refresh(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    return _decode_user(token, db, "refresh")

def _decode_user(token: str, db: Session, token_type: str):
    try:
        payload = decode_token(token, token_type)
        user_id = int(payload.get("sub"))
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
