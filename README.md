# Viajes Aventura

Aplicación CLI en Python para gestionar destinos turísticos, paquetes y reservas.

## Requisitos

- Python 3.10 o superior.
- No requiere paquetes externos.

## Ejecución

Desde la carpeta `projecto4`:

```powershell
python main.py
```

La base de datos SQLite se crea automáticamente en `viajes_aventura.db`.

## Funcionalidades

- Registro e inicio de sesión con contraseñas protegidas mediante PBKDF2-SHA256 y salt.
- CRUD de destinos con costo base.
- CRUD de paquetes con costo calculado a partir de sus destinos.
- Consulta de itinerario, fechas y disponibilidad de los paquetes.
- Creación, consulta, actualización y cancelación de reservas; los cambios sincronizan los cupos.
- Capacidad total y cupos disponibles sincronizados al editar o cancelar reservas.
- Rechazo de paquetes con fecha de inicio pasada.
- Acceso de administración restringido al primer usuario registrado; los siguientes se registran como clientes.

El primer registro es una configuración inicial para esta aplicación académica local. En una
instalación real, la creación y recuperación de cuentas administradoras debe realizarse mediante
un procedimiento controlado.

## Pruebas

```powershell
python -m unittest discover -s tests -v
```

Los cambios de esquema compatibles se aplican al iniciar la aplicación, conservando la base de
datos SQLite existente.
