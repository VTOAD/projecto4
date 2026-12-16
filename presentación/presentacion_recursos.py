"""Funciones compartidas para solicitar y mostrar datos de los recursos."""

import json
import math
import re
from dataclasses import dataclass
from typing import Any, Callable
from urllib.parse import urlsplit

from prettytable import HRuleStyle, PrettyTable

from negocio.cliente_api import ErrorAPI


@dataclass(frozen=True)
class Campo:
    etiqueta: str
    ruta: str
    tipo: str = "texto"


def _solicitar_id(mensaje: str = "Ingrese un ID positivo: ") -> int:
    """Solicita un identificador entero positivo y repite ante entradas inválidas."""
    while True:
        valor = input(mensaje).strip()
        try:
            resource_id = int(valor)
        except ValueError:
            print("Ingrese un número entero válido.")
            continue
        if resource_id > 0:
            return resource_id
        print("El ID debe ser mayor que cero.")


def _solicitar_campo(campo: Campo) -> Any:
    """Solicita un campo y valida el tipo definido para el recurso."""
    while True:
        valor = input(f"{campo.etiqueta}: ").strip()
        if not valor:
            print("El valor no puede quedar vacío.")
            continue

        if campo.tipo == "entero":
            try:
                numero = int(valor)
            except ValueError:
                print("Ingrese un número entero válido.")
                continue
            if numero > 0:
                return numero
            print("El valor debe ser mayor que cero.")
            continue

        if campo.tipo == "decimal":
            try:
                numero = float(valor.replace(",", "."))
            except ValueError:
                print("Ingrese un número válido.")
                continue
            if math.isfinite(numero):
                return numero
            print("Ingrese un número finito.")
            continue

        if campo.tipo == "booleano":
            if valor.casefold() in ("s", "si", "sí", "true", "1"):
                return True
            if valor.casefold() in ("n", "no", "false", "0"):
                return False
            print("Ingrese sí o no.")
            continue

        if campo.tipo == "correo" and not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", valor
        ):
            print("Ingrese un correo válido, por ejemplo nombre@dominio.com.")
            continue

        if campo.tipo == "url":
            try:
                partes = urlsplit(valor)
                url_valida = (
                    partes.scheme in {"http", "https"}
                    and bool(partes.netloc)
                    and bool(partes.hostname)
                    and not any(caracter.isspace() for caracter in valor)
                    and (partes.port is None or 1 <= partes.port <= 65535)
                )
            except ValueError:
                url_valida = False
            if not url_valida:
                print("Ingrese una URL completa que comience con http:// o https://.")
                continue

        return valor


def _asignar_ruta(datos: dict[str, Any], ruta: str, valor: Any) -> None:
    partes = ruta.split(".")
    destino = datos
    for parte in partes[:-1]:
        destino = destino.setdefault(parte, {})
    destino[partes[-1]] = valor


def _obtener_ruta(datos: dict[str, Any], ruta: str) -> Any:
    valor: Any = datos
    for parte in ruta.split("."):
        if not isinstance(valor, dict):
            return ""
        valor = valor.get(parte, "")
    return valor


def _solicitar_datos(campos: tuple[Campo, ...]) -> dict[str, Any]:
    datos: dict[str, Any] = {}
    for campo in campos:
        _asignar_ruta(datos, campo.ruta, _solicitar_campo(campo))
    return datos


def _mostrar_tabla(campos: tuple[Campo, ...], registros: list[dict[str, Any]]) -> None:
    tabla = PrettyTable(hrules=HRuleStyle.ALL)
    tabla.field_names = ["ID"] + [campo.etiqueta for campo in campos]
    tabla.max_width = 40
    for registro in registros:
        tabla.add_row(
            [registro.get("id", "—")]
            + [_obtener_ruta(registro, campo.ruta) for campo in campos]
        )
    print(tabla)


def obtener_registros(
    campos: tuple[Campo, ...], obtener_todos: Callable[[], list[dict[str, Any]]]
) -> None:
    """Consulta y muestra todos los registros de un recurso."""
    try:
        registros = obtener_todos()
    except ErrorAPI as exc:
        print(f"No se pudieron obtener los registros: {exc}")
        return
    if registros:
        _mostrar_tabla(campos, registros)
    else:
        print("La API no devolvió registros.")


def obtener_registro(
    nombre: str,
    campos: tuple[Campo, ...],
    obtener_por_id: Callable[[int], dict[str, Any] | None],
) -> None:
    """Solicita un ID y muestra el registro encontrado."""
    resource_id = _solicitar_id(f"Ingrese ID del {nombre}: ")
    try:
        registro = obtener_por_id(resource_id)
    except ErrorAPI as exc:
        print(f"No se pudo obtener el {nombre}: {exc}")
        return
    if registro is None:
        print(f"No se encontró el {nombre} {resource_id}.")
        return
    _mostrar_tabla(campos, [registro])


def ejecutar_operacion(accion: Callable[[], Any], mensaje: str) -> None:
    """Ejecuta una operación de escritura y presenta su respuesta o error."""
    try:
        respuesta = accion()
    except ErrorAPI as exc:
        print(f"No se pudo completar la operación: {exc}")
        return
    print(mensaje)
    if respuesta is not None:
        print(json.dumps(respuesta, ensure_ascii=False, indent=2))
