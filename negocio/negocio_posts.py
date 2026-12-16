"""Operaciones de negocio para el recurso posts de JSONPlaceholder."""

from typing import Any

from auxiliares.urls import posts_url
from negocio.cliente_api import (
    actualizar,
    crear,
    eliminar,
    obtener_por_id,
    obtener_todos,
)


def get_posts() -> list[dict[str, Any]]:
    return obtener_todos(posts_url)


def get_post_by_id(post_id: int) -> dict[str, Any] | None:
    return obtener_por_id(f"{posts_url}/{post_id}")


def post_posts(user_id: int, title: str, body: str) -> Any:
    post = {"userId": user_id, "title": title, "body": body}
    return crear(posts_url, post)


def update_post(post_id: int, user_id: int, title: str, body: str) -> Any:
    post = {"userId": user_id, "title": title, "body": body}
    return actualizar(f"{posts_url}/{post_id}", post)


def delete_post(post_id: int) -> None:
    eliminar(f"{posts_url}/{post_id}")
