"""Operaciones de negocio para el recurso todos de JSONPlaceholder."""

from typing import Any

from auxiliares.urls import todos_url
from negocio.cliente_api import (
    actualizar,
    crear,
    eliminar,
    obtener_por_id,
    obtener_todos,
)


def get_todos() -> list[dict[str, Any]]:
    return obtener_todos(todos_url)


def get_todo_by_id(todo_id: int) -> dict[str, Any] | None:
    return obtener_por_id(f"{todos_url}/{todo_id}")


def post_todos(user_id: int, title: str, completed: bool) -> Any:
    todo = {"userId": user_id, "title": title, "completed": completed}
    return crear(todos_url, todo)


def update_todo(todo_id: int, user_id: int, title: str, completed: bool) -> Any:
    todo = {"userId": user_id, "title": title, "completed": completed}
    return actualizar(f"{todos_url}/{todo_id}", todo)


def delete_todo(todo_id: int) -> None:
    eliminar(f"{todos_url}/{todo_id}")
