from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
from database import get_db
from dependencies import get_current_user, get_owned_note
from schemas import NoteCreate, NoteRead

router = APIRouter()


@router.post("/notes", status_code=201, response_model=NoteRead)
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


@router.get("/notes", response_model=list[NoteRead])
def list_notes(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return db.scalars(
        select(models.Note).where(models.Note.user_id == current_user.id)
    ).all()


@router.get("/notes/{note_id}", response_model=NoteRead)
def get_note(note: models.Note = Depends(get_owned_note)):
    return note


@router.put("/notes/{note_id}", response_model=NoteRead)
def update_note(
    note_data: NoteCreate,
    note: models.Note = Depends(get_owned_note),
    db: Session = Depends(get_db),
):
    note.title = note_data.title
    note.content = note_data.content
    db.commit()
    db.refresh(note)
    return note


@router.delete("/notes/{note_id}", status_code=204)
def delete_note(
    note: models.Note = Depends(get_owned_note),
    db: Session = Depends(get_db),
):
    db.delete(note)
    db.commit()