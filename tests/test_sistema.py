import os
import sqlite3
import tempfile
import unittest
from datetime import date, timedelta

from negocio.repositorios import (
    RepositorioDestinos,
    RepositorioPaquetes,
    RepositorioReservas,
    RepositorioUsuarios,
)
from negocio.seguridad import crear_hash, verificar_password


class PruebaSistema(unittest.TestCase):
    def setUp(self):
        archivo = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        archivo.close()
        self.ruta = archivo.name
        self.fecha_inicio = date.today() + timedelta(days=30)
        self.fecha_fin = self.fecha_inicio + timedelta(days=10)
        self.usuarios = RepositorioUsuarios(self.ruta)
        self.destinos = RepositorioDestinos(self.ruta)
        self.paquetes = RepositorioPaquetes(self.ruta)
        self.reservas = RepositorioReservas(self.ruta)
        for repositorio in (
            self.usuarios,
            self.destinos,
            self.paquetes,
            self.reservas,
        ):
            repositorio.inicializar()

    def tearDown(self):
        for repositorio in (
            self.usuarios,
            self.destinos,
            self.paquetes,
            self.reservas,
        ):
            repositorio.cerrar()
        os.unlink(self.ruta)

    def test_password_y_autenticacion(self):
        hash_password = crear_hash("ClaveSegura123")
        self.assertTrue(verificar_password("ClaveSegura123", hash_password))
        self.assertFalse(verificar_password("Incorrecta123", hash_password))
        usuario = self.usuarios.crear("Ana", "ana@example.com", "ClaveSegura123")
        self.assertIsNotNone(self.usuarios.autenticar("ana@example.com", "ClaveSegura123"))
        self.assertIsNone(self.usuarios.autenticar("ana@example.com", "incorrecta"))
        self.assertEqual(usuario.email, "ana@example.com")
        self.assertEqual(usuario.rol, "administrador")
        cliente = self.usuarios.crear("Luis", "luis@example.com", "OtraClave123")
        self.assertEqual(cliente.rol, "cliente")

    def test_flujo_destino_paquete_reserva(self):
        destino = self.destinos.crear(
            "Torres del Paine", "Chile", "Parque nacional", 850000
        )
        paquete = self.paquetes.crear(
            "Aventura Patagonia",
            "Recorrido turístico",
            self.fecha_inicio,
            self.fecha_fin,
            1,
            [destino.id],
        )
        self.assertEqual(paquete.costo, 850000)
        self.assertEqual(paquete.capacidad_total, 1)
        self.assertEqual(self.paquetes.listar_disponibles(), [paquete])
        usuario = self.usuarios.crear("Luis", "luis@example.com", "ClaveSegura123")

        reserva = self.reservas.crear(usuario.id, paquete.id)
        self.assertEqual(reserva.estado, "confirmada")
        self.assertEqual(self.paquetes.obtener(paquete.id).cupos, 0)
        self.assertEqual(len(self.reservas.listar_usuario(usuario.id)), 1)
        self.assertEqual(
            self.reservas.listar_usuario(usuario.id)[0].nombre_paquete,
            "Aventura Patagonia",
        )
        self.assertEqual(self.paquetes.listar_disponibles(), [])
        with self.assertRaises(ValueError):
            self.reservas.crear(usuario.id, paquete.id)
        self.assertEqual(self.paquetes.listar_disponibles(), [])
        self.assertTrue(self.reservas.cancelar(reserva.id, usuario.id))
        self.assertEqual(self.paquetes.obtener(paquete.id).cupos, 1)
        nueva_reserva = self.reservas.crear(usuario.id, paquete.id)
        self.assertEqual(nueva_reserva.estado, "confirmada")

    def test_crud_destinos_y_paquetes(self):
        destino_1 = self.destinos.crear("Santiago", "Chile", "Capital", 100000)
        destino_2 = self.destinos.crear("Mendoza", "Argentina", "Montaña", 150000)
        self.assertTrue(
            self.destinos.actualizar(
                destino_1.id, "Santiago Centro", "Chile", "Capital", 120000
            )
        )
        self.assertEqual(self.destinos.listar()[0].costo_base, 150000)

        paquete = self.paquetes.crear(
            "Escapada",
            "Dos destinos",
            self.fecha_inicio,
            self.fecha_fin,
            4,
            [destino_1.id, destino_2.id],
        )
        self.assertEqual(paquete.costo, 270000)
        self.assertEqual(
            self.paquetes.listar_nombres_destino(paquete.id),
            ["Mendoza", "Santiago Centro"],
        )
        self.assertTrue(
            self.paquetes.actualizar(
                paquete.id,
                "Escapada modificada",
                "Un destino",
                self.fecha_inicio + timedelta(days=1),
                self.fecha_fin + timedelta(days=1),
                3,
                [destino_1.id],
            )
        )
        actualizado = self.paquetes.obtener(paquete.id)
        self.assertEqual(actualizado.costo, 120000)
        self.assertEqual(actualizado.capacidad_total, 3)
        self.assertEqual(actualizado.destinos_ids, [destino_1.id])
        self.assertTrue(self.paquetes.eliminar(paquete.id))
        self.assertIsNone(self.paquetes.obtener(paquete.id))
        self.assertEqual(self.paquetes.listar_todos(), [])
        self.assertTrue(self.destinos.eliminar(destino_2.id))
        self.assertNotIn(destino_2.id, [destino.id for destino in self.destinos.listar()])

    def test_actualiza_reserva_y_sincroniza_cupos(self):
        destino = self.destinos.crear("Puerto Varas", "Chile", "Lagos", 70000)
        paquete_original = self.paquetes.crear(
            "Sur", "Paquete original", self.fecha_inicio, self.fecha_fin, 2, [destino.id]
        )
        paquete_nuevo = self.paquetes.crear(
            "Norte", "Paquete alternativo", self.fecha_inicio, self.fecha_fin, 1, [destino.id]
        )
        usuario = self.usuarios.crear("Eva", "eva@example.com", "ClaveSegura123")
        reserva = self.reservas.crear(usuario.id, paquete_original.id)
        fecha_reserva_original = reserva.fecha_reserva

        self.assertTrue(
            self.reservas.actualizar(reserva.id, usuario.id, paquete_nuevo.id)
        )
        actualizada = self.reservas.listar_usuario(usuario.id)[0]
        self.assertEqual(actualizada.paquete_id, paquete_nuevo.id)
        self.assertEqual(actualizada.fecha_reserva, fecha_reserva_original)
        self.assertEqual(self.paquetes.obtener(paquete_original.id).cupos, 2)
        self.assertEqual(self.paquetes.obtener(paquete_nuevo.id).cupos, 0)

        with self.assertRaises(ValueError):
            self.reservas.actualizar(reserva.id, usuario.id, paquete_original.id + 999)
        self.assertEqual(self.reservas.listar_usuario(usuario.id)[0].paquete_id, paquete_nuevo.id)
        self.assertEqual(self.paquetes.obtener(paquete_nuevo.id).cupos, 0)

    def test_rechaza_fecha_pasada_y_capacidad_inferior_a_reservas(self):
        destino = self.destinos.crear("Valdivia", "Chile", "Ríos", 50000)
        with self.assertRaises(ValueError):
            self.destinos.crear("Invalido", "Chile", "Costo inválido", float("nan"))
        with self.assertRaises(ValueError):
            self.paquetes.crear(
                "Paquete pasado",
                "No reservable",
                date.today(),
                date.today() + timedelta(days=2),
                1,
                [destino.id],
            )

        paquete = self.paquetes.crear(
            "Fin de semana",
            "Viaje corto",
            self.fecha_inicio,
            self.fecha_fin,
            1,
            [destino.id],
        )
        usuario = self.usuarios.crear("Eva", "eva@example.com", "ClaveSegura123")
        reserva = self.reservas.crear(usuario.id, paquete.id)
        with self.assertRaises(ValueError):
            self.paquetes.actualizar(
                paquete.id,
                "Fin de semana",
                "Viaje corto",
                self.fecha_inicio,
                self.fecha_fin,
                0,
                [destino.id],
            )
        self.assertEqual(self.paquetes.obtener(paquete.id).cupos, 0)
        self.assertTrue(self.reservas.cancelar(reserva.id, usuario.id))

    def test_migra_esquema_anterior_sin_perder_reservas(self):
        archivo = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        archivo.close()
        ruta_legacy = archivo.name
        conexion = sqlite3.connect(ruta_legacy)
        conexion.executescript(
            """
            CREATE TABLE usuarios (
                id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE destinos (
                id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                pais TEXT NOT NULL,
                descripcion TEXT NOT NULL,
                activo INTEGER NOT NULL DEFAULT 1
            );
            CREATE TABLE paquetes (
                id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                descripcion TEXT NOT NULL,
                fecha_inicio TEXT NOT NULL,
                fecha_fin TEXT NOT NULL,
                costo REAL NOT NULL,
                cupos INTEGER NOT NULL,
                activo INTEGER NOT NULL DEFAULT 1
            );
            CREATE TABLE paquete_destino (
                paquete_id INTEGER NOT NULL,
                destino_id INTEGER NOT NULL,
                PRIMARY KEY (paquete_id, destino_id)
            );
            CREATE TABLE reservas (
                id INTEGER PRIMARY KEY,
                usuario_id INTEGER NOT NULL,
                paquete_id INTEGER NOT NULL,
                fecha_reserva TEXT NOT NULL,
                estado TEXT NOT NULL,
                UNIQUE(usuario_id, paquete_id)
            );
            INSERT INTO usuarios VALUES (1, 'Ana', 'ana@example.com', 'legacy-hash');
            INSERT INTO destinos VALUES (1, 'Valdivia', 'Chile', 'Ríos', 1);
            INSERT INTO paquetes VALUES (
                1, 'Viaje', 'Descripción', '2027-01-01', '2027-01-03', 50000, 1, 1
            );
            INSERT INTO reservas VALUES (
                1, 1, 1, '2026-12-01T10:00:00', 'confirmada'
            );
            """
        )
        conexion.commit()
        conexion.close()

        repositorio = RepositorioPaquetes(ruta_legacy)
        try:
            repositorio.inicializar()
            self.assertEqual(
                repositorio.conexion.execute(
                    "SELECT capacidad_total FROM paquetes WHERE id=1"
                ).fetchone()[0],
                2,
            )
            self.assertEqual(
                repositorio.conexion.execute(
                    "SELECT COUNT(*) FROM reservas WHERE id=1"
                ).fetchone()[0],
                1,
            )
            repositorio.inicializar()
            self.assertEqual(
                repositorio.conexion.execute(
                    "SELECT capacidad_total FROM paquetes WHERE id=1"
                ).fetchone()[0],
                2,
            )
        finally:
            repositorio.cerrar()
            os.unlink(ruta_legacy)


if __name__ == "__main__":
    unittest.main()
