# FastAPI

La aplicación trabaja con notas. Una nota tiene:

* title: string
* content: string
* deadline: date
* completed: boolean

La base de datos usa directamente "title" como clave primaria.

Se censuran palabrotas con asteriscos en el contenido de la nota.

* GET notes?has_deadlined=false&is_completed=false : Devuelve la lista de notas que satisfacen las condiciones que se hayan introducido. Las dos condiciones son opcionales.
* GET notes/{title} : Devuelve una nota dado su título. Sensible a mayúsculas. 404 si no existe.
* POST notes/ : Crea una nota pasando el JSON de la nota. Si ya existe, devuelve un error 400.
* DELETE notes/{titulo} : Borra una nota dado su título. Sensible a mayúsculas. 404 si no existe.
* PUT notes/{titulo} : Actualiza una nota dado su título. Sensible a mayúsculas. 404 si no existe.
