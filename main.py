from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from pydantic import BaseModel, ConfigDict, Field
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
import models

app = FastAPI()


class NoteCreate(BaseModel):
    title: str
    content: str


class NoteRead(BaseModel):
    id: int
    title: str
    content: str

    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=128)


class UserRead(BaseModel):
    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    user_id = decode_access_token(token)
    user = db.get(models.User, user_id) if user_id is not None else None
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


@app.get("/")
def root():
    return {"message": "Hello World"}


# @app.post("/notes", status_code=201)
# def create_note(note: NoteCreate):
#     new_note = {"id": len(notes) + 1, "title": note.title, "content": note.content}
#     notes.append(new_note)
#     return new_note


@app.post("/notes", status_code=201, response_model=NoteRead)
def create_note(
    note: NoteCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    new_note = models.Note(
        title=note.title,
        content=note.content,
        user_id=current_user.id,
    )
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return new_note


@app.get("/notes", response_model=list[NoteRead])
def list_notes(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return db.scalars(
        select(models.Note).where(models.Note.user_id == current_user.id)
    ).all()


@app.get("/notes/{note_id}", response_model=NoteRead)
def get_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    note = db.scalar(
        select(models.Note).where(
            models.Note.id == note_id,
            models.Note.user_id == current_user.id,
        )
    )
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@app.put("/notes/{note_id}", response_model=NoteRead)
def update_note(
    note_id: int,
    note: NoteCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    existing = db.scalar(
        select(models.Note).where(
            models.Note.id == note_id,
            models.Note.user_id == current_user.id,
        )
    )
    if existing is None:
        raise HTTPException(status_code=404, detail="Note not found")
    existing.title = note.title
    existing.content = note.content
    db.commit()
    db.refresh(existing)
    return existing


@app.delete("/notes/{note_id}", status_code=204)
def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    existing = db.scalar(
        select(models.Note).where(
            models.Note.id == note_id,
            models.Note.user_id == current_user.id,
        )
    )
    if existing is None:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(existing)
    db.commit()


@app.post("/register", status_code=201, response_model=UserRead)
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


@app.post("/login", response_model=Token)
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


@app.get("/me", response_model=UserRead)
def read_me(current_user: models.User = Depends(get_current_user)):
    return current_user
