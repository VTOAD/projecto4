"""Operaciones de negocio para el recurso photos de JSONPlaceholder."""

from typing import Any

from auxiliares.urls import photos_url
from negocio.cliente_api import (
    actualizar,
    crear,
    eliminar,
    obtener_por_id,
    obtener_todos,
)


def get_photos() -> list[dict[str, Any]]:
    return obtener_todos(photos_url)


def get_photo_by_id(photo_id: int) -> dict[str, Any] | None:
    return obtener_por_id(f"{photos_url}/{photo_id}")


def post_photos(album_id: int, title: str, url: str, thumbnail_url: str) -> Any:
    photo = {
        "albumId": album_id,
        "title": title,
        "url": url,
        "thumbnailUrl": thumbnail_url,
    }
    return crear(photos_url, photo)


def update_photo(
    photo_id: int, album_id: int, title: str, url: str, thumbnail_url: str
) -> Any:
    photo = {
        "albumId": album_id,
        "title": title,
        "url": url,
        "thumbnailUrl": thumbnail_url,
    }
    return actualizar(f"{photos_url}/{photo_id}", photo)


def delete_photo(photo_id: int) -> None:
    eliminar(f"{photos_url}/{photo_id}")
