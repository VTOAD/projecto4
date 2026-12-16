"""Interfaz para las operaciones disponibles sobre photos."""

from negocio import (
    get_photos,
    get_photo_by_id,
    post_photos,
    update_photo,
    delete_photo,
)
from presentación.presentacion_recursos import (
    Campo,
    _solicitar_datos,
    _solicitar_id,
    ejecutar_operacion,
    obtener_registro,
    obtener_registros,
)


CAMPOS_PHOTO = (
    Campo("Id álbum", "albumId", "entero"),
    Campo("Título", "title"),
    Campo("URL", "url", "url"),
    Campo("URL miniatura", "thumbnailUrl", "url"),
)


def obtener_photos() -> None:
    obtener_registros(CAMPOS_PHOTO, get_photos)


def obtener_photo_por_id() -> None:
    obtener_registro("photo", CAMPOS_PHOTO, get_photo_by_id)


def crear_photo() -> None:
    datos = _solicitar_datos(CAMPOS_PHOTO)
    ejecutar_operacion(
        lambda: post_photos(
            datos["albumId"], datos["title"], datos["url"], datos["thumbnailUrl"]
        ),
        "Photo enviada mediante POST:",
    )


def actualizar_photo() -> None:
    photo_id = _solicitar_id("Ingrese ID de la photo: ")
    datos = _solicitar_datos(CAMPOS_PHOTO)
    ejecutar_operacion(
        lambda: update_photo(
            photo_id,
            datos["albumId"],
            datos["title"],
            datos["url"],
            datos["thumbnailUrl"],
        ),
        f"Solicitud PUT enviada para la photo {photo_id}:",
    )


def eliminar_photo() -> None:
    photo_id = _solicitar_id("Ingrese ID de la photo: ")
    ejecutar_operacion(
        lambda: delete_photo(photo_id),
        f"Photo {photo_id} eliminada con éxito.",
    )
