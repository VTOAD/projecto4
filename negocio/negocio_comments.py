"""Operaciones de negocio para el recurso comments de JSONPlaceholder."""

from typing import Any

from auxiliares.urls import comments_url
from negocio.cliente_api import (
    actualizar,
    crear,
    eliminar,
    obtener_por_id,
    obtener_todos,
)


def get_comments() -> list[dict[str, Any]]:
    return obtener_todos(comments_url)


def get_comment_by_id(comment_id: int) -> dict[str, Any] | None:
    return obtener_por_id(f"{comments_url}/{comment_id}")


def post_comments(post_id: int, name: str, email: str, body: str) -> Any:
    comment = {"postId": post_id, "name": name, "email": email, "body": body}
    return crear(comments_url, comment)


def update_comment(
    comment_id: int, post_id: int, name: str, email: str, body: str
) -> Any:
    comment = {"postId": post_id, "name": name, "email": email, "body": body}
    return actualizar(f"{comments_url}/{comment_id}", comment)


def delete_comment(comment_id: int) -> None:
    eliminar(f"{comments_url}/{comment_id}")
