# Informe Técnico - Viajes Aventura

## 1. Presentación

Viajes Aventura requiere una aplicación para administrar destinos, paquetes turísticos y reservas.
El objetivo es reemplazar procesos manuales, mantener registros persistentes y proteger los datos
de los usuarios.

## 2. Trazabilidad de requerimientos

| Requerimiento | Modelo | Implementación | Prueba |
|---|---|---|---|
| RF-01 Destinos CRUD | `Destino` | `RepositorioDestinos` | Crear, listar, actualizar y eliminar |
| RF-02 Paquetes | `Paquete` | `RepositorioPaquetes` | CRUD, destinos asociados y costo calculado |
| RF-03 Disponibilidad | `Paquete.cupos` | `listar_disponibles` | Filtra paquetes futuros con cupos |
| RF-04 Usuarios y autenticación | `Usuario` | `RepositorioUsuarios` | Crear usuario y verificar credenciales |
| RF-05 Reservas | `Reserva` | `RepositorioReservas` | Crear reserva y descontar cupo |
| RF-06 Historial | `Reserva` | `listar_usuario` | Consultar reservas por usuario |
| RF-07 Actualizar o cancelar reservas | `Reserva` | `actualizar`, `cancelar` | Cambiar de paquete disponible o cancelar; sincronizar cupos |
| RNF-03 Seguridad | Seguridad | `seguridad.py` | Hash PBKDF2-SHA256 con salt |

El primer usuario registrado recibe el rol administrador para configurar la aplicación local;
los registros posteriores reciben el rol cliente. Las operaciones administrativas requieren
sesión de administrador.

## 3. Diagrama de clases UML

```mermaid
classDiagram
    class Usuario {
        +int id
        +str nombre
        +str email
        +registrar()
        +autenticar()
    }
    class Destino {
        +int id
        +str nombre
        +str pais
        +str descripcion
        +float costo_base
        +bool activo
    }
    class Paquete {
        +int id
        +str nombre
        +date fecha_inicio
        +date fecha_fin
        +float costo
        +int cupos
        +int capacidad_total
        +bool activo
    }
    class Reserva {
        +int id
        +int usuario_id
        +int paquete_id
        +str estado
        +confirmar()
        +actualizar()
        +cancelar()
    }
    Usuario "1" --> "0..*" Reserva
    Paquete "1" --> "0..*" Reserva
    Paquete "1..*" --> "1..*" Destino
```

## 4. Diagrama de casos de uso

```mermaid
flowchart LR
    Cliente((Cliente)) --> R[Registrarse]
    Cliente --> A[Iniciar sesión]
    Cliente --> C[Consultar paquetes]
    Cliente --> H[Consultar reservas]
    Cliente --> M[Actualizar reserva]
    Cliente --> X[Cancelar reserva]

    Administrador((Administrador)) --> D[Gestionar destinos]
    Administrador --> P[Gestionar paquetes]
```

## 5. BPMN de reserva

```mermaid
flowchart TD
    A[Cliente inicia sesión] --> B{Credenciales válidas?}
    B -->|No| C[Mostrar error]
    B -->|Sí| D[Consultar paquetes disponibles]
    D --> E{Existe cupo disponible?}
    E -->|No| F[Informar falta de cupos]
    E -->|Sí| G[Crear reserva]
    G --> H[Descontar cupo]
    H --> I[Guardar reserva]
    I --> J[Mostrar confirmación]
```

## 6. Planificación ágil

### Roles sugeridos

- Líder de Proyecto: coordinación y seguimiento.
- Analista: requerimientos, trazabilidad y documentación.
- Desarrollador Backend: POO, SQLite y seguridad.
- Responsable de Calidad: pruebas y validación.

### Product Backlog priorizado

1. Configurar estructura y persistencia.
2. Implementar registro y autenticación segura.
3. Implementar CRUD de destinos.
4. Implementar paquetes y destinos asociados.
5. Implementar reservas, historial y actualización de reservas.
6. Implementar cancelación y sincronización de cupos.
7. Ejecutar pruebas y corregir errores.
8. Completar informe y preparación de defensa.

### Sprints sugeridos

- Sprint 1: análisis, roles y modelo de datos.
- Sprint 2: usuarios y destinos.
- Sprint 3: paquetes y reservas.
- Sprint 4: seguridad, pruebas, informe y defensa.
