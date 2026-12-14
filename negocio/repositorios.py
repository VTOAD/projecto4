import sqlite3
import math
import re
from datetime import date, datetime
from pathlib import Path

from negocio.modelos import Destino, Paquete, Reserva, Usuario
from negocio.seguridad import crear_hash, verificar_password


class BaseRepositorio:
    def __init__(self, ruta_bd: str | None = None):
        base = Path(__file__).resolve().parent.parent
        self.ruta_bd = ruta_bd or str(base / "viajes_aventura.db")
        self.conexion = sqlite3.connect(self.ruta_bd)
        self.conexion.row_factory = sqlite3.Row

    def cerrar(self):
        self.conexion.close()

    def inicializar(self):
        self.conexion.executescript(
            """
            PRAGMA foreign_keys = ON;
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                rol TEXT NOT NULL DEFAULT 'cliente'
            );
            CREATE TABLE IF NOT EXISTS destinos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                pais TEXT NOT NULL,
                descripcion TEXT NOT NULL,
                costo_base REAL NOT NULL DEFAULT 0 CHECK(costo_base >= 0),
                activo INTEGER NOT NULL DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS paquetes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT NOT NULL,
                fecha_inicio TEXT NOT NULL,
                fecha_fin TEXT NOT NULL,
                costo REAL NOT NULL CHECK(costo >= 0),
                cupos INTEGER NOT NULL CHECK(cupos >= 0),
                capacidad_total INTEGER NOT NULL DEFAULT 0 CHECK(capacidad_total >= 0),
                activo INTEGER NOT NULL DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS paquete_destino (
                paquete_id INTEGER NOT NULL,
                destino_id INTEGER NOT NULL,
                PRIMARY KEY (paquete_id, destino_id),
                FOREIGN KEY (paquete_id) REFERENCES paquetes(id) ON DELETE CASCADE,
                FOREIGN KEY (destino_id) REFERENCES destinos(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS reservas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                paquete_id INTEGER NOT NULL,
                fecha_reserva TEXT NOT NULL,
                estado TEXT NOT NULL CHECK(estado IN ('confirmada', 'cancelada')),
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
                FOREIGN KEY (paquete_id) REFERENCES paquetes(id)
            );
            """
        )
        self._agregar_columna_si_falta(
            "usuarios", "rol", "TEXT NOT NULL DEFAULT 'cliente'"
        )
        self._agregar_columna_si_falta(
            "destinos", "costo_base", "REAL NOT NULL DEFAULT 0"
        )
        self._agregar_columna_si_falta(
            "paquetes", "activo", "INTEGER NOT NULL DEFAULT 1"
        )
        self._migrar_reservas()
        self._migrar_capacidad_paquetes()
        self.conexion.commit()

    def _agregar_columna_si_falta(self, tabla: str, columna: str, definicion: str):
        columnas = {
            fila["name"]
            for fila in self.conexion.execute(f"PRAGMA table_info({tabla})")
        }
        if columna not in columnas:
            self.conexion.execute(
                f"ALTER TABLE {tabla} ADD COLUMN {columna} {definicion}"
            )

    def _migrar_reservas(self):
        indices = self.conexion.execute("PRAGMA index_list(reservas)").fetchall()
        for indice in indices:
            if not indice["unique"] or indice["origin"] != "u":
                continue
            columnas = [
                fila["name"]
                for fila in self.conexion.execute(
                    f"PRAGMA index_info({indice['name']})"
                )
            ]
            if columnas != ["usuario_id", "paquete_id"]:
                continue

            self.conexion.commit()
            self.conexion.execute("PRAGMA foreign_keys=OFF")
            with self.conexion:
                self.conexion.execute("ALTER TABLE reservas RENAME TO reservas_antiguas")
                self.conexion.execute(
                    """
                    CREATE TABLE reservas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        usuario_id INTEGER NOT NULL,
                        paquete_id INTEGER NOT NULL,
                        fecha_reserva TEXT NOT NULL,
                        estado TEXT NOT NULL CHECK(estado IN ('confirmada', 'cancelada')),
                        FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
                        FOREIGN KEY (paquete_id) REFERENCES paquetes(id)
                    )
                    """
                )
                self.conexion.execute(
                    "INSERT INTO reservas SELECT * FROM reservas_antiguas"
                )
                self.conexion.execute("DROP TABLE reservas_antiguas")
            self.conexion.execute("PRAGMA foreign_keys=ON")
            break
        self.conexion.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_reserva_activa "
            "ON reservas(usuario_id, paquete_id) WHERE estado='confirmada'"
        )

    def _migrar_capacidad_paquetes(self):
        self._agregar_columna_si_falta(
            "paquetes", "capacidad_total", "INTEGER NOT NULL DEFAULT 0"
        )
        self.conexion.execute(
            """
            UPDATE paquetes
            SET capacidad_total = cupos + (
                SELECT COUNT(*) FROM reservas
                WHERE reservas.paquete_id = paquetes.id
                AND reservas.estado = 'confirmada'
            )
            WHERE capacidad_total = 0
            """
        )


class RepositorioUsuarios(BaseRepositorio):
    def crear(self, nombre: str, email: str, password: str) -> Usuario:
        nombre = nombre.strip()
        email = email.strip().lower()
        if not nombre:
            raise ValueError("El nombre es obligatorio.")
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ValueError("El correo electrónico no tiene un formato válido.")
        password_hash = crear_hash(password)
        with self.conexion:
            total_usuarios = self.conexion.execute(
                "SELECT COUNT(*) FROM usuarios"
            ).fetchone()[0]
            rol = "administrador" if total_usuarios == 0 else "cliente"
            cursor = self.conexion.execute(
                "INSERT INTO usuarios(nombre, email, password_hash, rol) "
                "VALUES (?, ?, ?, ?)",
                (nombre, email, password_hash, rol),
            )
        return Usuario(cursor.lastrowid, nombre, email, rol)

    def autenticar(self, email: str, password: str) -> Usuario | None:
        fila = self.conexion.execute(
            "SELECT * FROM usuarios WHERE email = ?", (email.strip().lower(),)
        ).fetchone()
        if fila is None or not verificar_password(password, fila["password_hash"]):
            return None
        return Usuario(fila["id"], fila["nombre"], fila["email"], fila["rol"])


class RepositorioDestinos(BaseRepositorio):
    def crear(
        self, nombre: str, pais: str, descripcion: str, costo_base: float
    ) -> Destino:
        if not all(part.strip() for part in (nombre, pais, descripcion)):
            raise ValueError("Todos los datos del destino son obligatorios.")
        if not math.isfinite(costo_base) or costo_base < 0:
            raise ValueError("El costo base debe ser un valor finito no negativo.")
        cursor = self.conexion.execute(
            "INSERT INTO destinos(nombre, pais, descripcion, costo_base) "
            "VALUES (?, ?, ?, ?)",
            (nombre.strip(), pais.strip(), descripcion.strip(), costo_base),
        )
        self.conexion.commit()
        return Destino(cursor.lastrowid, nombre, pais, descripcion, costo_base)

    def actualizar(
        self,
        destino_id: int,
        nombre: str,
        pais: str,
        descripcion: str,
        costo_base: float,
    ) -> bool:
        if not all(part.strip() for part in (nombre, pais, descripcion)):
            raise ValueError("Todos los datos del destino son obligatorios.")
        if not math.isfinite(costo_base) or costo_base < 0:
            raise ValueError("El costo base debe ser un valor finito no negativo.")
        cursor = self.conexion.execute(
            "UPDATE destinos SET nombre=?, pais=?, descripcion=?, costo_base=? "
            "WHERE id=? AND activo=1",
            (nombre.strip(), pais.strip(), descripcion.strip(), costo_base, destino_id),
        )
        self.conexion.commit()
        return cursor.rowcount > 0

    def eliminar(self, destino_id: int) -> bool:
        cursor = self.conexion.execute(
            "UPDATE destinos SET activo=0 WHERE id=? AND activo=1", (destino_id,)
        )
        self.conexion.commit()
        return cursor.rowcount > 0

    def listar(self) -> list[Destino]:
        filas = self.conexion.execute(
            "SELECT * FROM destinos WHERE activo=1 ORDER BY nombre"
        ).fetchall()
        return [
            Destino(
                f["id"],
                f["nombre"],
                f["pais"],
                f["descripcion"],
                f["costo_base"],
                bool(f["activo"]),
            )
            for f in filas
        ]


class RepositorioPaquetes(BaseRepositorio):
    def crear(
        self,
        nombre: str,
        descripcion: str,
        fecha_inicio: date,
        fecha_fin: date,
        cupos: int,
        destinos_ids: list[int],
    ) -> Paquete:
        nombre = nombre.strip()
        descripcion = descripcion.strip()
        if not nombre or not descripcion:
            raise ValueError("El nombre y la descripción son obligatorios.")
        if fecha_inicio <= date.today():
            raise ValueError("La fecha de inicio del paquete debe ser futura.")
        if fecha_fin < fecha_inicio:
            raise ValueError("La fecha final no puede ser anterior a la inicial.")
        if cupos < 0:
            raise ValueError("Los cupos deben ser cero o mayores.")
        if not destinos_ids:
            raise ValueError("Debe seleccionar al menos un destino.")
        destinos_ids = list(dict.fromkeys(destinos_ids))
        with self.conexion:
            costo = self._calcular_costo(destinos_ids)
            cursor = self.conexion.execute(
                "INSERT INTO paquetes(nombre, descripcion, fecha_inicio, fecha_fin, "
                "costo, cupos, capacidad_total) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    nombre,
                    descripcion,
                    fecha_inicio.isoformat(),
                    fecha_fin.isoformat(),
                    costo,
                    cupos,
                    cupos,
                ),
            )
            paquete_id = cursor.lastrowid
            self.conexion.executemany(
                "INSERT INTO paquete_destino(paquete_id, destino_id) VALUES (?, ?)",
                [(paquete_id, destino_id) for destino_id in destinos_ids],
            )
        return Paquete(
            paquete_id,
            nombre,
            descripcion,
            fecha_inicio,
            fecha_fin,
            costo,
            cupos,
            cupos,
            destinos_ids,
        )

    def _calcular_costo(self, destinos_ids: list[int]) -> float:
        if not destinos_ids or any(destino_id <= 0 for destino_id in destinos_ids):
            raise ValueError("Seleccione al menos un destino válido.")
        placeholders = ",".join("?" for _ in destinos_ids)
        filas = self.conexion.execute(
            f"SELECT id, costo_base FROM destinos "
            f"WHERE activo=1 AND id IN ({placeholders})",
            destinos_ids,
        ).fetchall()
        if len(filas) != len(destinos_ids):
            raise ValueError("Uno o más destinos no existen o están inactivos.")
        costo = sum(fila["costo_base"] for fila in filas)
        if not math.isfinite(costo):
            raise ValueError("El costo total del paquete excede el valor permitido.")
        return costo

    def actualizar(
        self,
        paquete_id: int,
        nombre: str,
        descripcion: str,
        fecha_inicio: date,
        fecha_fin: date,
        cupos: int,
        destinos_ids: list[int],
    ) -> bool:
        nombre = nombre.strip()
        descripcion = descripcion.strip()
        if not nombre or not descripcion:
            raise ValueError("El nombre y la descripción son obligatorios.")
        if fecha_inicio <= date.today():
            raise ValueError("La fecha de inicio del paquete debe ser futura.")
        if fecha_fin < fecha_inicio:
            raise ValueError("La fecha final no puede ser anterior a la inicial.")
        if cupos < 0:
            raise ValueError("La capacidad total debe ser cero o mayor.")
        if not destinos_ids:
            raise ValueError("Debe seleccionar al menos un destino.")
        destinos_ids = list(dict.fromkeys(destinos_ids))

        with self.conexion:
            existe = self.conexion.execute(
                "SELECT id FROM paquetes WHERE id=? AND activo=1", (paquete_id,)
            ).fetchone()
            if existe is None:
                return False
            reservas_activas = self.conexion.execute(
                "SELECT COUNT(*) FROM reservas "
                "WHERE paquete_id=? AND estado='confirmada'",
                (paquete_id,),
            ).fetchone()[0]
            if cupos < reservas_activas:
                raise ValueError(
                    "La capacidad no puede ser menor que las reservas confirmadas."
                )
            costo = self._calcular_costo(destinos_ids)
            self.conexion.execute(
                "UPDATE paquetes SET nombre=?, descripcion=?, fecha_inicio=?, "
                "fecha_fin=?, costo=?, cupos=?, capacidad_total=? "
                "WHERE id=? AND activo=1",
                (
                    nombre,
                    descripcion,
                    fecha_inicio.isoformat(),
                    fecha_fin.isoformat(),
                    costo,
                    cupos - reservas_activas,
                    cupos,
                    paquete_id,
                ),
            )
            self.conexion.execute(
                "DELETE FROM paquete_destino WHERE paquete_id=?", (paquete_id,)
            )
            self.conexion.executemany(
                "INSERT INTO paquete_destino(paquete_id, destino_id) VALUES (?, ?)",
                [(paquete_id, destino_id) for destino_id in destinos_ids],
            )
        return True

    def eliminar(self, paquete_id: int) -> bool:
        cursor = self.conexion.execute(
            "UPDATE paquetes SET activo=0 WHERE id=? AND activo=1", (paquete_id,)
        )
        self.conexion.commit()
        return cursor.rowcount > 0

    def listar_disponibles(self) -> list[Paquete]:
        filas = self.conexion.execute(
            "SELECT * FROM paquetes WHERE cupos > 0 AND activo=1 "
            "AND fecha_inicio > ? ORDER BY fecha_inicio",
            (date.today().isoformat(),),
        ).fetchall()
        return [self._fila_a_paquete(fila) for fila in filas]

    def listar_todos(self) -> list[Paquete]:
        filas = self.conexion.execute(
            "SELECT * FROM paquetes WHERE activo=1 ORDER BY fecha_inicio"
        ).fetchall()
        return [self._fila_a_paquete(fila) for fila in filas]

    def _fila_a_paquete(self, f: sqlite3.Row) -> Paquete:
        destinos = self.conexion.execute(
            "SELECT destino_id FROM paquete_destino WHERE paquete_id=?", (f["id"],)
        ).fetchall()
        return Paquete(
            f["id"],
            f["nombre"],
            f["descripcion"],
            date.fromisoformat(f["fecha_inicio"]),
            date.fromisoformat(f["fecha_fin"]),
            f["costo"],
            f["cupos"],
            f["capacidad_total"],
            [d["destino_id"] for d in destinos],
        )

    def obtener(self, paquete_id: int) -> Paquete | None:
        f = self.conexion.execute(
            "SELECT * FROM paquetes WHERE id=? AND activo=1", (paquete_id,)
        ).fetchone()
        if f is None:
            return None
        destinos = self.conexion.execute(
            "SELECT destino_id FROM paquete_destino WHERE paquete_id=?", (paquete_id,)
        ).fetchall()
        return Paquete(
            f["id"], f["nombre"], f["descripcion"], date.fromisoformat(f["fecha_inicio"]),
            date.fromisoformat(f["fecha_fin"]), f["costo"], f["cupos"],
            f["capacidad_total"],
            [d["destino_id"] for d in destinos],
        )

    def listar_nombres_destino(self, paquete_id: int) -> list[str]:
        filas = self.conexion.execute(
            """
            SELECT d.nombre
            FROM destinos d
            JOIN paquete_destino pd ON pd.destino_id=d.id
            WHERE pd.paquete_id=?
            ORDER BY d.nombre
            """,
            (paquete_id,),
        ).fetchall()
        return [fila["nombre"] for fila in filas]

class RepositorioReservas(BaseRepositorio):
    def crear(self, usuario_id: int, paquete_id: int) -> Reserva:
        fecha_reserva = datetime.now().isoformat(timespec="seconds")
        try:
            with self.conexion:
                reserva_existente = self.conexion.execute(
                    "SELECT id FROM reservas "
                    "WHERE usuario_id=? AND paquete_id=? AND estado='confirmada'",
                    (usuario_id, paquete_id),
                ).fetchone()
                if reserva_existente is not None:
                    raise ValueError("Ya existe una reserva activa para este paquete.")
                cursor_cupo = self.conexion.execute(
                    "UPDATE paquetes SET cupos=cupos-1 "
                    "WHERE id=? AND cupos>0 AND activo=1 AND fecha_inicio>?",
                    (paquete_id, date.today().isoformat()),
                )
                if cursor_cupo.rowcount == 0:
                    raise ValueError("No hay cupos disponibles.")
                cursor = self.conexion.execute(
                    "INSERT INTO reservas(usuario_id, paquete_id, fecha_reserva, estado) "
                    "VALUES (?, ?, ?, 'confirmada')",
                    (usuario_id, paquete_id, fecha_reserva),
                )
            return Reserva(
                cursor.lastrowid,
                usuario_id,
                paquete_id,
                fecha_reserva,
                "confirmada",
            )
        except sqlite3.IntegrityError as exc:
            raise ValueError("La reserva no puede crearse: datos inválidos o reserva duplicada.") from exc

    def listar_usuario(self, usuario_id: int) -> list[Reserva]:
        filas = self.conexion.execute(
            """
            SELECT r.*, p.nombre AS nombre_paquete
            FROM reservas r
            JOIN paquetes p ON p.id = r.paquete_id
            WHERE r.usuario_id=?
            ORDER BY r.id DESC
            """,
            (usuario_id,),
        ).fetchall()
        return [
            Reserva(
                f["id"],
                f["usuario_id"],
                f["paquete_id"],
                f["fecha_reserva"],
                f["estado"],
                f["nombre_paquete"],
            )
            for f in filas
        ]

    def actualizar(self, reserva_id: int, usuario_id: int, paquete_nuevo_id: int) -> bool:
        """Cambia una reserva confirmada a otro paquete con cupos disponibles."""
        try:
            with self.conexion:
                reserva = self.conexion.execute(
                    "SELECT paquete_id FROM reservas "
                    "WHERE id=? AND usuario_id=? AND estado='confirmada'",
                    (reserva_id, usuario_id),
                ).fetchone()
                if reserva is None:
                    return False

                paquete_actual_id = reserva["paquete_id"]
                if paquete_actual_id == paquete_nuevo_id:
                    return True

                duplicada = self.conexion.execute(
                    "SELECT id FROM reservas "
                    "WHERE usuario_id=? AND paquete_id=? AND estado='confirmada'",
                    (usuario_id, paquete_nuevo_id),
                ).fetchone()
                if duplicada is not None:
                    raise ValueError("Ya existe una reserva activa para ese paquete.")

                cupo = self.conexion.execute(
                    "UPDATE paquetes SET cupos=cupos-1 "
                    "WHERE id=? AND cupos>0 AND activo=1 AND fecha_inicio>?",
                    (paquete_nuevo_id, date.today().isoformat()),
                )
                if cupo.rowcount == 0:
                    raise ValueError("El paquete elegido no tiene cupos disponibles.")

                self.conexion.execute(
                    "UPDATE paquetes SET cupos=cupos+1 WHERE id=?",
                    (paquete_actual_id,),
                )
                self.conexion.execute(
                    "UPDATE reservas SET paquete_id=? WHERE id=?",
                    (paquete_nuevo_id, reserva_id),
                )
            return True
        except sqlite3.IntegrityError as exc:
            raise ValueError("La reserva no puede actualizarse: datos inválidos o duplicados.") from exc

    def cancelar(self, reserva_id: int, usuario_id: int) -> bool:
        with self.conexion:
            fila = self.conexion.execute(
                "SELECT paquete_id FROM reservas "
                "WHERE id=? AND usuario_id=? AND estado='confirmada'",
                (reserva_id, usuario_id),
            ).fetchone()
            if fila is None:
                return False
            self.conexion.execute(
                "UPDATE reservas SET estado='cancelada' WHERE id=?",
                (reserva_id,),
            )
            self.conexion.execute(
                "UPDATE paquetes SET cupos=cupos+1 WHERE id=?",
                (fila["paquete_id"],),
            )
        return True
