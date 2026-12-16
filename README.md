# JSONPlaceholder CRUD

Aplicación de consola en Python para consultar y ejecutar operaciones CRUD sobre
los recursos de JSONPlaceholder: `posts`, `comments`, `albums`, `photos`, `todos`
y `users`.

La aplicación sigue el orden de capas del repositorio indicado por el docente:
`auxiliares`, `negocio`, `presentación` y `main.py`. Cada recurso cuenta con un
módulo de negocio y otro de presentación, con sus operaciones en orden: GET
general, GET por ID, POST, PUT y DELETE. `cliente_api.py` y
`presentacion_recursos.py` reúnen validaciones y tareas comunes.

## Estructura

```text
auxiliares/
    __init__.py
    menus.py
    urls.py
negocio/
    cliente_api.py
    __init__.py
    negocio_posts.py
    negocio_comments.py
    negocio_albums.py
    negocio_photos.py
    negocio_todos.py
    negocio_users.py
presentación/
    __init__.py
    menu_api.py
    presentacion_posts.py
    presentacion_comments.py
    presentacion_albums.py
    presentacion_photos.py
    presentacion_todos.py
    presentacion_users.py
    presentacion_recursos.py
main.py
tests/
    test_jsonplaceholder.py
```

## Requisitos

- Python 3.10 o superior.
- Dependencias instaladas desde `requerimientos.txt`.
- Conexión a Internet para comunicarse con `https://jsonplaceholder.typicode.com`.

## Instalación y ejecución

Desde esta carpeta, instala las dependencias y ejecuta:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requerimientos.txt
.\.venv\Scripts\python.exe main.py
```

En el menú principal selecciona un recurso. Cada submenú permite consultar,
crear, actualizar y eliminar registros, además de volver al menú principal.

Los identificadores deben ser enteros positivos. También se validan correos en
`comments` y `users`, URLs HTTP/HTTPS en `photos`, y coordenadas numéricas en
`users`. Las solicitudes HTTP controlan respuestas no exitosas y fallos de
conexión, mostrando mensajes comprensibles.

## Consideración sobre JSONPlaceholder

JSONPlaceholder es una API de pruebas: POST, PUT y DELETE responden a las
solicitudes, pero no guardan cambios persistentes. La aplicación muestra las
respuestas recibidas sin asumir que los datos hayan quedado almacenados.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
