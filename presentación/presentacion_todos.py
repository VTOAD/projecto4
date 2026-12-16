"""Interfaz para las operaciones disponibles sobre todos."""

from negocio import (
    get_todos,
    get_todo_by_id,
    post_todos,
    update_todo,
    delete_todo,
)
from presentación.presentacion_recursos import (
    Campo,
    _solicitar_datos,
    _solicitar_id,
    ejecutar_operacion,
    obtener_registro,
    obtener_registros,
)


CAMPOS_TODO = (
    Campo("Id usuario", "userId", "entero"),
    Campo("Título", "title"),
    Campo("Completada", "completed", "booleano"),
)


def obtener_todos() -> None:
    obtener_registros(CAMPOS_TODO, get_todos)


def obtener_todo_por_id() -> None:
    obtener_registro("todo", CAMPOS_TODO, get_todo_by_id)


def crear_todo() -> None:
    datos = _solicitar_datos(CAMPOS_TODO)
    ejecutar_operacion(
        lambda: post_todos(
            datos["userId"], datos["title"], datos["completed"]
        ),
        "Todo enviado mediante POST:",
    )


def actualizar_todo() -> None:
    todo_id = _solicitar_id("Ingrese ID del todo: ")
    datos = _solicitar_datos(CAMPOS_TODO)
    ejecutar_operacion(
        lambda: update_todo(
            todo_id, datos["userId"], datos["title"], datos["completed"]
        ),
        f"Solicitud PUT enviada para el todo {todo_id}:",
    )


def eliminar_todo() -> None:
    todo_id = _solicitar_id("Ingrese ID del todo: ")
    ejecutar_operacion(
        lambda: delete_todo(todo_id),
        f"Todo {todo_id} eliminado con éxito.",
    )
