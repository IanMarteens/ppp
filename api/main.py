import logging

from datetime import date                   
import re

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, field_validator, model_validator

from sqlalchemy import Column, Date, String, Boolean, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Ejemplo con FastAPI",
    description="Una API de ejemplo con base de datos SQLite.",
    version="1.0.0"
)

class Censor:
    @staticmethod
    def censor_text(text: str) -> str:
        # Lista de palabras a censurar
        censored_words = ["teta", "culo", "pedro"]
        # Expresión regular para encontrar las palabras censuradas
        pattern = re.compile(r'\b(' + '|'.join(censored_words) + r')\b', re.IGNORECASE)
        # Reemplaza las palabras censuradas con asteriscos
        return pattern.sub(lambda x: '*' * len(x.group()), text)

DATABASE_URL = "sqlite:///./usuarios.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

class NoteDB(Base):
    __tablename__ = "notes"

    title = Column(String, primary_key=True, index=True)
    content = Column(String, nullable=False)
    deadline = Column(Date, nullable=False, default=date.today())
    completed = Column(Boolean, nullable=False, default=False)

Base.metadata.create_all(bind=engine)

class Note(BaseModel):
    title: str = Field(default="Nueva nota")
    content: str = Field(default="Pendiente")
    deadline: date = Field(default=date.today())
    completed: bool = Field(default=False)

    @field_validator("title")
    def validate_title(cls, value):
        if not value:
            raise ValueError("El título no puede estar vacío")
        return value

    @field_validator("content")
    def validate_content(cls, value):
        if not value:
            raise ValueError("El contenido no puede estar vacío")
        return Censor.censor_text(value)

@app.get("/")
def read_root():
    logger.info("Accediendo a la raíz de la API")
    return {"message": "Hello FastAPI"}

@app.get("/notes", response_model=list[Note])
def get_notes(is_completed: bool | None = False, has_deadlined: bool | None = None):
    logger.info("Obteniendo todas las notas según su estado")

    session = SessionLocal()
    query = session.query(NoteDB)
    if is_completed is not None:
        query = query.filter(NoteDB.completed == is_completed)
    if has_deadlined is True:
        notes = query.filter(NoteDB.deadline < date.today()).all()
    elif has_deadlined is False:
        notes = query.filter(NoteDB.deadline >= date.today()).all()
    else:
        notes = query.all()
    session.close()
    return [Note(title=note.title, content=note.content, deadline=note.deadline, completed=note.completed) for note in notes]

@app.get("/notes/{title}", response_model=Note)
def get_note(title: str):
    logger.info(f"Obteniendo nota: {title}")

    db = SessionLocal()
    note_db = db.query(NoteDB).filter(NoteDB.title == title).first()
    db.close()
    if note_db is None:
        raise HTTPException(status_code=404, detail="Nota no encontrada")

    return Note(title=note_db.title, content=note_db.content, deadline=note_db.deadline, completed=note_db.completed)

@app.post("/notes/")
def create_note(note: Note):
    logger.info(f"Nueva nota: {note}")
    
    db = SessionLocal()
    note_db = db.query(NoteDB).filter(NoteDB.title == note.title).first()
    # Chequea si existe el usuario.
    # SELECT * FROM users WHERE email= <<valor del email>> LIMIT 1;
    if note_db is not None:
        db.close()
        raise HTTPException(status_code=400, detail="El título ya está registrado")

    note_db = NoteDB(title=note.title, content=note.content, deadline=note.deadline, completed=note.completed)
    db.add(note_db)
    db.commit()
    db.refresh(note_db)
    db.close()
    logger.info(f"✅ Nota guardada en DB: {note_db.title}")
    return {
        "msg": "Nota registrada correctamente",
        "nota": note_db
    }

@app.delete("/notes/{title}")
def delete_note(title: str):
    logger.info(f"Eliminando nota: {title}")

    db = SessionLocal()
    note_db = db.query(NoteDB).filter(NoteDB.title == title).first()
    if note_db is None:
        db.close()
        raise HTTPException(status_code=404, detail="Nota no encontrada")

    db.delete(note_db)
    db.commit()
    db.close()
    logger.info(f"Nota eliminada: {title}")
    return {"msg": "Nota eliminada correctamente"}

@app.put("/notes/{title}")
def update_note(title: str, note: Note):
    logger.info(f"Actualizando nota: {title}")

    db = SessionLocal()
    note_db = db.query(NoteDB).filter(NoteDB.title == title).first()
    if note_db is None:
        db.close()
        raise HTTPException(status_code=204, detail="Nota no encontrada")

    if note.title != title:
        existing_note = db.query(NoteDB).filter(NoteDB.title == note.title).first()
        if existing_note is not None:
            db.close()
            raise HTTPException(status_code=400, detail="El título ya lo usa otra nota")

    note_db.title = note.title
    note_db.content = note.content
    note_db.deadline = note.deadline
    note_db.completed = note.completed
    db.commit()
    db.refresh(note_db)
    db.close()
    logger.info(f"Nota actualizada: {note.title}")
    return {
        "msg": "Nota actualizada correctamente",
        "nota": note
    }