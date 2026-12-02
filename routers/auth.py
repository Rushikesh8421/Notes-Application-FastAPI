from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
from database import get_db
from dependencies import get_current_user
from schemas import Token, UserCreate, UserRead
from security import create_access_token, hash_password, verify_password

router = APIRouter()


@router.post("/register", status_code=201, response_model=UserRead)
def register(user: UserCreate, db: Session = Depends(get_db)):
    existing = db.scalar(
        select(models.User).where(models.User.username == user.username)
    )
    if existing is not None:
        raise HTTPException(status_code=409, detail="Username already taken")

    new_user = models.User(
        username=user.username,
        hashed_password=hash_password(user.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.scalar(
        select(models.User).where(models.User.username == form_data.username)
    )
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=UserRead)
def read_me(current_user: models.User = Depends(get_current_user)):
    return current_user