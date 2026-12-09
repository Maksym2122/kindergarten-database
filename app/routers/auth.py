from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AppUser
from app.schemas import TokenOut, UserOut
from app.security import create_token, get_current_user, verify_password

router = APIRouter(prefix="/api/auth", tags=["Автентифікація"])


@router.post("/token", response_model=TokenOut)
def login_for_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.scalar(select(AppUser).where(AppUser.login == form_data.username))
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невірний логін або пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenOut(access_token=create_token(user))


@router.get("/me", response_model=UserOut)
def read_me(current_user: AppUser = Depends(get_current_user)):
    return current_user