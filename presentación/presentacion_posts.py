"""Interfaz para las operaciones disponibles sobre posts."""

from negocio import (
    get_posts,
    get_post_by_id,
    post_posts,
    update_post,
    delete_post,
)
from presentación.presentacion_recursos import (
    Campo,
    _solicitar_datos,
    _solicitar_id,
    ejecutar_operacion,
    obtener_registro,
    obtener_registros,
)


CAMPOS_POST = (
    Campo("Id usuario", "userId", "entero"),
    Campo("Título", "title"),
    Campo("Contenido", "body"),
)


def obtener_posts() -> None:
    obtener_registros(CAMPOS_POST, get_posts)


def obtener_post_por_id() -> None:
    obtener_registro("post", CAMPOS_POST, get_post_by_id)


def crear_post() -> None:
    datos = _solicitar_datos(CAMPOS_POST)
    ejecutar_operacion(
        lambda: post_posts(datos["userId"], datos["title"], datos["body"]),
        "Publicación enviada mediante POST:",
    )


def actualizar_post() -> None:
    post_id = _solicitar_id("Ingrese ID de la publicación: ")
    datos = _solicitar_datos(CAMPOS_POST)
    ejecutar_operacion(
        lambda: update_post(post_id, datos["userId"], datos["title"], datos["body"]),
        f"Solicitud PUT enviada para la publicación {post_id}:",
    )


def eliminar_post() -> None:
    post_id = _solicitar_id("Ingrese ID de la publicación: ")
    ejecutar_operacion(
        lambda: delete_post(post_id),
        f"Publicación {post_id} eliminada con éxito.",
    )
