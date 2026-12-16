"""Operaciones de negocio para el recurso users de JSONPlaceholder."""

from typing import Any

from auxiliares.urls import users_url
from negocio.cliente_api import actualizar, crear, eliminar, obtener_por_id, obtener_todos


def get_users() -> list[dict[str, Any]]:
    return obtener_todos(users_url)


def get_user_by_id(user_id: int) -> dict[str, Any] | None:
    return obtener_por_id(f"{users_url}/{user_id}")


def post_users(data: dict[str, Any]) -> Any:
    return crear(users_url, data)


def update_user(user_id: int, data: dict[str, Any]) -> Any:
    return actualizar(f"{users_url}/{user_id}", data)


def delete_user(user_id: int) -> None:
    eliminar(f"{users_url}/{user_id}")
