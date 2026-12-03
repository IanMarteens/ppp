import logging

from datetime import date

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, field_validator, model_validator

from sqlalchemy import Column, Date, Integer, String, Boolean, create_engine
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

DATABASE_URL = "sqlite:///./usuarios.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

class NoteDB(Base):
    __tablename__ = "notes"

    title = Column(String, primary_key=True, index=True)
    content = Column(String, nullable=False)
    deadline = Column(Date, nullable=False, default=date.today())

Base.metadata.create_all(bind=engine)

class Note(BaseModel):
    title: str = Field(default="Nueva nota")
    content: str = Field(default="Pendiente")
    deadline: date = Field(default=date.today())

    @field_validator("title")
    def validate_title(cls, value):
        if not value:
            raise ValueError("El título no puede estar vacío")
        return value

    @field_validator("content")
    def validate_content(cls, value):
        if not value:
            raise ValueError("El contenido no puede estar vacío")
        return value

@app.get("/")
def read_root():
    logger.info("Accediendo a la raíz de la API")
    return {"message": "Hello FastAPI"}

@app.get("/notes", response_model=list[Note])
def get_notes():
    logger.info("Obteniendo todas las notas")
    session = SessionLocal()
    notes = session.query(NoteDB).all()
    session.close()
    return [Note(title=note.title, content=note.content, deadline=note.deadline) for note in notes]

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

    note_db = NoteDB(title=note.title, content=note.content, deadline=note.deadline)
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