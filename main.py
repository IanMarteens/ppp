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

class UserDB(Base):
    __tablename__ = "users"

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