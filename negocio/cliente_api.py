"""Cliente común para realizar solicitudes HTTP a JSONPlaceholder."""

from typing import Any

import requests


TIEMPO_ESPERA = 10


class ErrorAPI(Exception):
    """Error legible producido al comunicarse con la API."""


def solicitar(metodo: str, url: str, datos: dict[str, Any] | None = None) -> Any:
    """Realiza una solicitud HTTP y devuelve el JSON de una respuesta exitosa."""
    try:
        respuesta = requests.request(
            metodo,
            url,
            json=datos,
            timeout=TIEMPO_ESPERA,
        )
    except requests.RequestException as exc:
        raise ErrorAPI(f"No se pudo conectar con JSONPlaceholder: {exc}") from exc

    if not 200 <= respuesta.status_code < 300:
        detalle = respuesta.reason or "Error HTTP"
        raise ErrorAPI(f"La API respondió HTTP {respuesta.status_code}: {detalle}.")

    if respuesta.status_code == 204 or not respuesta.content:
        return None

    try:
        return respuesta.json()
    except ValueError as exc:
        raise ErrorAPI("La API devolvió una respuesta JSON no válida.") from exc


def obtener_todos(url: str) -> list[dict[str, Any]]:
    """Obtiene todos los registros del recurso."""
    datos = solicitar("GET", url)
    if datos is None:
        return []
    if not isinstance(datos, list):
        raise ErrorAPI("La API devolvió un formato inesperado para la lista.")
    return datos


def obtener_por_id(url: str) -> dict[str, Any] | None:
    """Obtiene un registro por su identificador."""
    datos = solicitar("GET", url)
    if datos is None or datos == {}:
        return None
    if not isinstance(datos, dict):
        raise ErrorAPI("La API devolvió un formato inesperado para el registro.")
    return datos


def crear(url: str, datos: dict[str, Any]) -> Any:
    """Envía un registro nuevo mediante POST."""
    return solicitar("POST", url, datos)


def actualizar(url: str, datos: dict[str, Any]) -> Any:
    """Actualiza un registro mediante PUT."""
    return solicitar("PUT", url, datos)


def eliminar(url: str) -> None:
    """Solicita la eliminación de un registro mediante DELETE."""
    solicitar("DELETE", url)
