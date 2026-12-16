"""Operaciones de negocio para el recurso albums de JSONPlaceholder."""

from typing import Any

from auxiliares.urls import albums_url
from negocio.cliente_api import (
    actualizar,
    crear,
    eliminar,
    obtener_por_id,
    obtener_todos,
)


def get_albums() -> list[dict[str, Any]]:
    return obtener_todos(albums_url)


def get_album_by_id(album_id: int) -> dict[str, Any] | None:
    return obtener_por_id(f"{albums_url}/{album_id}")


def post_albums(user_id: int, title: str) -> Any:
    album = {"userId": user_id, "title": title}
    return crear(albums_url, album)


def update_album(album_id: int, user_id: int, title: str) -> Any:
    album = {"userId": user_id, "title": title}
    return actualizar(f"{albums_url}/{album_id}", album)


def delete_album(album_id: int) -> None:
    eliminar(f"{albums_url}/{album_id}")
