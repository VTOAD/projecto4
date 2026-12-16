"""Interfaz para las operaciones disponibles sobre albums."""

from negocio import (
    get_albums,
    get_album_by_id,
    post_albums,
    update_album,
    delete_album,
)
from presentación.presentacion_recursos import (
    Campo,
    _solicitar_datos,
    _solicitar_id,
    ejecutar_operacion,
    obtener_registro,
    obtener_registros,
)


CAMPOS_ALBUM = (
    Campo("Id usuario", "userId", "entero"),
    Campo("Título", "title"),
)


def obtener_albums() -> None:
    obtener_registros(CAMPOS_ALBUM, get_albums)


def obtener_album_por_id() -> None:
    obtener_registro("album", CAMPOS_ALBUM, get_album_by_id)


def crear_album() -> None:
    datos = _solicitar_datos(CAMPOS_ALBUM)
    ejecutar_operacion(
        lambda: post_albums(datos["userId"], datos["title"]),
        "Album enviado mediante POST:",
    )


def actualizar_album() -> None:
    album_id = _solicitar_id("Ingrese ID del album: ")
    datos = _solicitar_datos(CAMPOS_ALBUM)
    ejecutar_operacion(
        lambda: update_album(album_id, datos["userId"], datos["title"]),
        f"Solicitud PUT enviada para el album {album_id}:",
    )


def eliminar_album() -> None:
    album_id = _solicitar_id("Ingrese ID del album: ")
    ejecutar_operacion(
        lambda: delete_album(album_id),
        f"Album {album_id} eliminado con éxito.",
    )
