from datetime import date
from getpass import getpass
import sqlite3
from negocio.repositorios import (
    RepositorioUsuarios,
    RepositorioDestinos,
    RepositorioPaquetes,
    RepositorioReservas,
)


class MenuPrincipal:
    def __init__(self):
        self.usuarios = RepositorioUsuarios()
        self.destinos = RepositorioDestinos()
        self.paquetes = RepositorioPaquetes()
        self.reservas = RepositorioReservas()
        for repositorio in (self.usuarios, self.destinos, self.paquetes, self.reservas):
            repositorio.inicializar()
        self.usuario_actual = None

    def ejecutar(self):
        while True:
            print("\n=== VIAJES AVENTURA ===")
            print("1. Registrarse")
            print("2. Iniciar sesión")
            print("3. Gestionar destinos")
            print("4. Gestionar paquetes")
            print("5. Reservar paquete")
            print("6. Consultar mis reservas")
            print("7. Cancelar reserva")
            print("8. Cerrar sesión")
            print("9. Consultar paquetes disponibles")
            print("10. Actualizar reserva")
            print("0. Salir")
            opcion = input("Seleccione una opción: ").strip()
            try:
                if opcion == "1":
                    self.registrar()
                elif opcion == "2":
                    self.login()
                elif opcion == "3":
                    self.gestion_destinos()
                elif opcion == "4":
                    self.gestion_paquetes()
                elif opcion == "5":
                    self.reservar()
                elif opcion == "6":
                    self.mostrar_reservas()
                elif opcion == "7":
                    self.cancelar()
                elif opcion == "8":
                    self.usuario_actual = None
                    print("Sesión cerrada.")
                elif opcion == "9":
                    self.mostrar_paquetes_disponibles()
                elif opcion == "10":
                    self.actualizar_reserva()
                elif opcion == "0":
                    print("¡Hasta pronto!")
                    break
                else:
                    print("Opción no válida.")
            except (ValueError, sqlite3.IntegrityError) as exc:
                print(f"Error: {exc}")

    def registrar(self):
        nombre = input("Nombre: ").strip()
        email = input("Correo: ").strip()
        password = getpass("Contraseña (mínimo 8 caracteres): ")
        usuario = self.usuarios.crear(nombre, email, password)
        print(f"Usuario creado: {usuario.nombre} ({usuario.rol}).")

    def login(self):
        email = input("Correo: ").strip()
        password = getpass("Contraseña: ")
        usuario = self.usuarios.autenticar(email, password)
        if usuario:
            self.usuario_actual = usuario
            print(f"Sesión iniciada: {usuario.nombre}")
        else:
            print("Credenciales incorrectas.")

    def gestion_destinos(self):
        if not self._requiere_administrador():
            return
        print("\n-- Destinos --")
        print("1. Crear")
        print("2. Modificar")
        print("3. Eliminar")
        print("4. Listar")
        opcion = input("Seleccione: ").strip()
        if opcion == "1":
            destino = self.destinos.crear(
                input("Nombre: "),
                input("País: "),
                input("Descripción: "),
                float(input("Costo base: ").replace(",", ".")),
            )
            print(f"Destino creado con ID {destino.id}")
        elif opcion == "2":
            destino_id = int(input("ID: "))
            print("Destino actualizado." if self.destinos.actualizar(
                destino_id,
                input("Nombre: "),
                input("País: "),
                input("Descripción: "),
                float(input("Costo base: ").replace(",", ".")),
            ) else "Destino no encontrado.")
        elif opcion == "3":
            destino_id = int(input("ID: "))
            print("Destino eliminado." if self.destinos.eliminar(destino_id) else "Destino no encontrado.")
        elif opcion == "4":
            destinos = self.destinos.listar()
            if not destinos:
                print("No hay destinos registrados.")
            for destino in destinos:
                print(
                    f"{destino.id} | {destino.nombre} | {destino.pais} | "
                    f"{destino.descripcion} | ${destino.costo_base:.2f}"
                )

    def gestion_paquetes(self):
        if not self._requiere_administrador():
            return
        print("\n-- Paquetes --")
        print("1. Crear")
        print("2. Consultar paquetes")
        print("3. Modificar")
        print("4. Eliminar")
        opcion = input("Seleccione: ").strip()
        if opcion == "1":
            ids = self._seleccionar_destinos()
            paquete = self.paquetes.crear(
                input("Nombre: "),
                input("Descripción: "),
                date.fromisoformat(input("Fecha inicio (AAAA-MM-DD): ")),
                date.fromisoformat(input("Fecha fin (AAAA-MM-DD): ")),
                int(input("Capacidad total: ")),
                ids,
            )
            print(
                f"Paquete creado con ID {paquete.id}; "
                f"costo calculado: ${paquete.costo:.2f}"
            )
        elif opcion == "2":
            paquetes = self.paquetes.listar_todos()
            if not paquetes:
                print("No hay paquetes registrados.")
            self._imprimir_paquetes(paquetes)
        elif opcion == "3":
            paquete_id = int(input("ID del paquete a modificar: "))
            ids = self._seleccionar_destinos()
            actualizado = self.paquetes.actualizar(
                paquete_id,
                input("Nombre: "),
                input("Descripción: "),
                date.fromisoformat(input("Fecha inicio (AAAA-MM-DD): ")),
                date.fromisoformat(input("Fecha fin (AAAA-MM-DD): ")),
                int(input("Capacidad total: ")),
                ids,
            )
            print("Paquete actualizado." if actualizado else "Paquete no encontrado.")
        elif opcion == "4":
            paquete_id = int(input("ID del paquete a eliminar: "))
            print(
                "Paquete eliminado."
                if self.paquetes.eliminar(paquete_id)
                else "Paquete no encontrado."
            )

    def _seleccionar_destinos(self) -> list[int]:
        destinos = self.destinos.listar()
        if not destinos:
            raise ValueError("Primero debe registrar al menos un destino.")
        for destino in destinos:
            print(f"{destino.id}: {destino.nombre} (${destino.costo_base:.2f})")
        valores = input("IDs de destinos separados por coma: ").split(",")
        return [int(valor.strip()) for valor in valores if valor.strip()]

    def _requiere_administrador(self) -> bool:
        if self.usuario_actual is None:
            print("Debe iniciar sesión como administrador.")
            return False
        if self.usuario_actual.rol != "administrador":
            print("Esta operación está reservada para la cuenta administradora.")
            return False
        return True

    def reservar(self):
        if not self.usuario_actual:
            print("Debe iniciar sesión.")
            return
        paquetes = self.paquetes.listar_disponibles()
        if not paquetes:
            print("No hay paquetes disponibles.")
            return
        self._imprimir_paquetes(paquetes)
        paquete_id = int(input("ID del paquete: "))
        reserva = self.reservas.crear(self.usuario_actual.id, paquete_id)
        print(f"Reserva creada con ID {reserva.id}")

    def mostrar_paquetes_disponibles(self):
        paquetes = self.paquetes.listar_disponibles()
        if not paquetes:
            print("No hay paquetes disponibles.")
            return
        self._imprimir_paquetes(paquetes)

    def _imprimir_paquetes(self, paquetes):
        for paquete in paquetes:
            destinos = self.paquetes.listar_nombres_destino(paquete.id)
            itinerario = ", ".join(destinos) if destinos else "sin destinos"
            print(
                f"{paquete.id} | {paquete.nombre}\n"
                f"  {paquete.fecha_inicio} a {paquete.fecha_fin} | "
                f"${paquete.costo:.2f} | {paquete.cupos}/{paquete.capacidad_total} cupos disponibles\n"
                f"  {paquete.descripcion}\n"
                f"  Destinos: {itinerario}"
            )

    def mostrar_reservas(self):
        if not self.usuario_actual:
            print("Debe iniciar sesión.")
            return
        reservas = self.reservas.listar_usuario(self.usuario_actual.id)
        if not reservas:
            print("No tiene reservas.")
            return
        for reserva in reservas:
            print(
                f"{reserva.id} | {reserva.nombre_paquete} | "
                f"{reserva.fecha_reserva} | {reserva.estado}"
            )

    def cancelar(self):
        if not self.usuario_actual:
            print("Debe iniciar sesión.")
            return
        reserva_id = int(input("ID de reserva: "))
        print(
            "Reserva cancelada."
            if self.reservas.cancelar(reserva_id, self.usuario_actual.id)
            else "La reserva no fue encontrada o ya está cancelada."
        )

    def actualizar_reserva(self):
        if not self.usuario_actual:
            print("Debe iniciar sesión.")
            return
        reservas = [
            reserva
            for reserva in self.reservas.listar_usuario(self.usuario_actual.id)
            if reserva.estado == "confirmada"
        ]
        if not reservas:
            print("No tiene reservas confirmadas para actualizar.")
            return
        for reserva in reservas:
            print(f"{reserva.id} | {reserva.nombre_paquete}")
        reserva_id = int(input("ID de la reserva: "))
        paquetes = self.paquetes.listar_disponibles()
        if not paquetes:
            print("No hay paquetes disponibles para cambiar la reserva.")
            return
        self._imprimir_paquetes(paquetes)
        paquete_id = int(input("ID del nuevo paquete: "))
        if self.reservas.actualizar(reserva_id, self.usuario_actual.id, paquete_id):
            print("Reserva actualizada.")
        else:
            print("La reserva no fue encontrada o ya no está confirmada.")
