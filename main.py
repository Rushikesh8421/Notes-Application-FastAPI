from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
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


@app.get("/")
def root():
    return {"message": "Hello World"}


# @app.post("/notes", status_code=201)
# def create_note(note: NoteCreate):
#     new_note = {"id": len(notes) + 1, "title": note.title, "content": note.content}
#     notes.append(new_note)
#     return new_note


@app.post("/notes", status_code=201, response_model=NoteRead)
def create_note(note: NoteCreate, db: Session = Depends(get_db)):
    new_note = models.Note(title=note.title, content=note.content)
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return new_note


@app.get("/notes", response_model=list[NoteRead])
def list_notes(db: Session = Depends(get_db)):
    return db.scalars(select(models.Note)).all()


@app.get("/notes/{note_id}", response_model=NoteRead)
def get_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@app.put("/notes/{note_id}", response_model=NoteRead)
def update_note(note_id: int, note: NoteCreate, db: Session = Depends(get_db)):
    existing = db.get(models.Note, note_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Note not found")
    existing.title = note.title
    existing.content = note.content
    db.commit()
    db.refresh(existing)
    return existing


@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    existing = db.get(models.Note, note_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(existing)
    db.commit()
