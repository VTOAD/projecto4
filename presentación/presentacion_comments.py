"""Interfaz para las operaciones disponibles sobre comments."""

from negocio import (
    get_comments,
    get_comment_by_id,
    post_comments,
    update_comment,
    delete_comment,
)
from presentación.presentacion_recursos import (
    Campo,
    _solicitar_datos,
    _solicitar_id,
    ejecutar_operacion,
    obtener_registro,
    obtener_registros,
)


CAMPOS_COMMENT = (
    Campo("Id post", "postId", "entero"),
    Campo("Nombre", "name"),
    Campo("Correo", "email", "correo"),
    Campo("Contenido", "body"),
)


def obtener_comments() -> None:
    obtener_registros(CAMPOS_COMMENT, get_comments)


def obtener_comment_por_id() -> None:
    obtener_registro("comment", CAMPOS_COMMENT, get_comment_by_id)


def crear_comment() -> None:
    datos = _solicitar_datos(CAMPOS_COMMENT)
    ejecutar_operacion(
        lambda: post_comments(
            datos["postId"], datos["name"], datos["email"], datos["body"]
        ),
        "Comment enviado mediante POST:",
    )


def actualizar_comment() -> None:
    comment_id = _solicitar_id("Ingrese ID del comment: ")
    datos = _solicitar_datos(CAMPOS_COMMENT)
    ejecutar_operacion(
        lambda: update_comment(
            comment_id,
            datos["postId"],
            datos["name"],
            datos["email"],
            datos["body"],
        ),
        f"Solicitud PUT enviada para el comment {comment_id}:",
    )


def eliminar_comment() -> None:
    comment_id = _solicitar_id("Ingrese ID del comment: ")
    ejecutar_operacion(
        lambda: delete_comment(comment_id),
        f"Comment {comment_id} eliminado con éxito.",
    )
