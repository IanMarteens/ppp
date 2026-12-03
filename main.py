from fastapi import FastAPI

app = FastAPI(
    title="Ejemplo con FastAPI",
    description="Una API de ejemplo con base de datos SQLite.",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {"message": "Hello FastAPI"}