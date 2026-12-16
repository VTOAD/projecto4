"""Interfaz para las operaciones disponibles sobre users."""

from negocio import (
    get_users,
    get_user_by_id,
    post_users,
    update_user,
    delete_user,
)
from presentación.presentacion_recursos import (
    Campo,
    _solicitar_datos,
    _solicitar_id,
    ejecutar_operacion,
    obtener_registro,
    obtener_registros,
)


CAMPOS_USER = (
    Campo("Nombre", "name"),
    Campo("Nombre de usuario", "username"),
    Campo("Correo", "email", "correo"),
    Campo("Calle", "address.street"),
    Campo("Suite", "address.suite"),
    Campo("Ciudad", "address.city"),
    Campo("Código postal", "address.zipcode"),
    Campo("Latitud", "address.geo.lat", "decimal"),
    Campo("Longitud", "address.geo.lng", "decimal"),
    Campo("Teléfono", "phone"),
    Campo("Sitio web", "website"),
    Campo("Empresa", "company.name"),
    Campo("Frase de empresa", "company.catchPhrase"),
    Campo("Giro de empresa", "company.bs"),
)


def obtener_users() -> None:
    obtener_registros(CAMPOS_USER, get_users)


def obtener_user_por_id() -> None:
    obtener_registro("user", CAMPOS_USER, get_user_by_id)


def crear_user() -> None:
    datos = _solicitar_datos(CAMPOS_USER)
    ejecutar_operacion(
        lambda: post_users(datos),
        "User enviado mediante POST:",
    )


def actualizar_user() -> None:
    user_id = _solicitar_id("Ingrese ID del user: ")
    datos = _solicitar_datos(CAMPOS_USER)
    ejecutar_operacion(
        lambda: update_user(user_id, datos),
        f"Solicitud PUT enviada para el user {user_id}:",
    )


def eliminar_user() -> None:
    user_id = _solicitar_id("Ingrese ID del user: ")
    ejecutar_operacion(
        lambda: delete_user(user_id),
        f"User {user_id} eliminado con éxito.",
    )
