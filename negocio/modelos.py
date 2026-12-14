from dataclasses import dataclass
from datetime import date


@dataclass
class Destino:
    id: int | None
    nombre: str
    pais: str
    descripcion: str
    costo_base: float
    activo: bool = True


@dataclass
class Paquete:
    id: int | None
    nombre: str
    descripcion: str
    fecha_inicio: date
    fecha_fin: date
    costo: float
    cupos: int
    capacidad_total: int
    destinos_ids: list[int]


@dataclass
class Usuario:
    id: int | None
    nombre: str
    email: str
    rol: str = "cliente"


@dataclass
class Reserva:
    id: int | None
    usuario_id: int
    paquete_id: int
    fecha_reserva: str
    estado: str
    nombre_paquete: str = ""
