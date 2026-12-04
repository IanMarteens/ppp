import requests

URL_BASE = "http://127.0.0.1:8000"

# Get all notes
url_notes = URL_BASE + "/notes"
response = requests.get(url_notes)
if response.status_code == 200:
    for note in response.json():
        print(f"Nota: {note['title']}, Contenido: {note['content']}, Fecha límite: {note['deadline']}, Completada: {note['completed']}")
else:
    print(f"Error al obtener notas: {response.status_code}")

# Get not deadlined notes
url_notes = URL_BASE + "/notes?has_deadlined=false"
response = requests.get(url_notes)
if response.status_code == 200:
    for note in response.json():
        print(f"Nota: {note['title']}, Contenido: {note['content']}, Fecha límite: {note['deadline']}, Completada: {note['completed']}")
else:
    print(f"Error al obtener notas: {response.status_code}")
assert response.status_code == 200 or response.status_code == 404, f"Error al obtener notas: {response.status_code}"

# Create a new note, or discard if it already exists
crazy_note = {
    "title": "Drink",
    "content": "Drink alcohol to exhaustion",
    "deadline": "2036-12-31",
    "completed": False
}
url_notes = URL_BASE + "/notes/"
response = requests.post(url_notes, json=crazy_note)
print(f"Código de respuesta: {response.status_code}")
print(f"Respuesta: {response.json()}")
assert response.status_code == 200 or response.status_code == 400, f"Error al obtener notas: {response.status_code}"

# Delete a note
url_notes = URL_BASE + "/notes/Drink"
response = requests.delete(url_notes)
print(f"Código de respuesta: {response.status_code}")
assert response.status_code == 200, f"Error al eliminar nota: {response.status_code}"
