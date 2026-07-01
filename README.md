# API de Gestión de Solicitudes y Reportes — Grupo 2

Backend desarrollado con **FastAPI + SQLite** para la gestión de solicitudes de clientes y reportes administrativos de la Consultora Tech Solutions.

Esta API trabaja en conjunto con la API del Equipo 1 (Gestión de Clientes y Servicios), que debe estar corriendo en `http://127.0.0.1:5000` para que las validaciones y reportes funcionen correctamente.

---

## Cómo levantar la API

### 1. Activar el entorno virtual

```bash
venv\Scripts\Activate.ps1
```

### 2. Levantar el servidor

```bash
python -m uvicorn app.main:app --reload --port 8080
```

### 3. (Opcional) Cargar datos de prueba

```bash
python seed.py
```

Carga consultores, administradores y solicitudes de ejemplo. Los `id_cliente`/`id_plan` de ejemplo (1, 2, 3) asumen que la API del Equipo 1 ya corrió su propio `seed.py` (clientes y planes se consultan en vivo ahí, no se guardan en esta base).

La API queda disponible en `http://127.0.0.1:8080`.

La documentación interactiva (Swagger) está en `http://127.0.0.1:8080/docs`.

> La API del Equipo 1 debe estar corriendo en `http://127.0.0.1:5000` antes de usar esta API.

---

## Módulo de Solicitudes

Las solicitudes representan los pedidos que realizan los clientes: modificaciones de servicios, reclamos o cambios de plan (upgrades).

### Tipos de solicitud (categoria)

| categoria | Descripción | ¿Requiere id_plan? |
|---|---|---|
| `Modificación` | El cliente pide cambiar algo de su servicio (fecha, horario, etc.) | No |
| `Reclamo` | El cliente tiene una queja o problema con el servicio | No |
| `Upgrade` | El cliente quiere cambiar a un plan superior | Sí |

### Estados posibles de una solicitud

```
Pendiente → Asignada → En Proceso → Resuelta → Cerrada
```

### SLA automático según plan del cliente

Al crear una solicitud, el sistema consulta automáticamente el plan del cliente a la API del Equipo 1 y asigna el tiempo estimado de resolución:

| Plan | SLA (horas) |
|---|---|
| Premium | 4 hs |
| Profesional | 24 hs |
| Básico | 48 hs |

---

### POST /solicitudes/ — Crear una solicitud

Crea una nueva solicitud. El `id_cliente` debe existir en el sistema del Equipo 1.

**Body para una Modificación:**
```json
{
  "descripcion": "Solicito cambiar la fecha de la reunión semanal al jueves",
  "categoria": "Modificación",
  "id_cliente": 1
}
```

**Body para un Reclamo:**
```json
{
  "descripcion": "El módulo de descarga de reportes no funciona correctamente",
  "categoria": "Reclamo",
  "id_cliente": 2
}
```

**Body para un Upgrade:**
```json
{
  "descripcion": "Quiero cambiar al plan Profesional para obtener mejor SLA",
  "categoria": "Upgrade",
  "id_cliente": 3,
  "id_plan": 2
}
```

> Para un Upgrade es obligatorio incluir `id_plan` con el ID del plan al que quiere cambiar el cliente. Si no se incluye, la solicitud se crea igual pero sin plan de destino registrado.

**Respuesta exitosa (200):**
```json
{
  "descripcion": "Quiero cambiar al plan Profesional para obtener mejor SLA",
  "categoria": "Upgrade",
  "id_cliente": 3,
  "id_plan": 2,
  "id_solicitud": 8,
  "estado": "Pendiente",
  "prioridad": "Media",
  "fecha_creacion": "2026-06-27T21:14:04",
  "fecha_resolucion": null,
  "tiempo_estimado_resolucion": 4,
  "tiempo_real_resolucion": null,
  "id_consultor": null
}
```

> El `tiempo_estimado_resolucion` se calcula según el **plan actual** del cliente (no el plan solicitado en el upgrade). El cliente 3 del seed del Equipo 1 tiene plan Premium (SLA 4hs), por eso da 4 y no 48.

**Errores posibles:**
- `400` — El `id_cliente` no existe en el sistema
- `400` — El `id_plan` no existe en el sistema (solo si se manda en un Upgrade)

---

### GET /solicitudes/ — Listar solicitudes

Devuelve todas las solicitudes. Se puede filtrar por estado.

**Sin filtro:**
```
GET /solicitudes/
```

**Filtrando por estado:**
```
GET /solicitudes/?estado=Pendiente
GET /solicitudes/?estado=Resuelta
```

---

### GET /solicitudes/{id_solicitud} — Ver detalle de una solicitud

```
GET /solicitudes/1
```

Devuelve el detalle completo de la solicitud con ese ID. Si no existe devuelve `404`.

---

### PUT /solicitudes/{id_solicitud}/estado — Actualizar estado y asignar consultor

Permite cambiar el estado de una solicitud y opcionalmente asignarle un consultor.

**Cambiar solo el estado:**
```
PUT /solicitudes/1/estado?nuevo_estado=Asignada
```

**Cambiar estado y asignar consultor:**
```
PUT /solicitudes/1/estado?nuevo_estado=En Proceso&id_consultor=1
```

**Estados válidos:** `Pendiente`, `Asignada`, `En Proceso`, `Resuelta`, `Cerrada`

---

### PUT /solicitudes/{id_solicitud}/resolver — Marcar como resuelta

Marca la solicitud como **Resuelta** y registra el tiempo real que tomó resolverla (en horas).

```
PUT /solicitudes/1/resolver?tiempo_real=3
```

Esto permite comparar el tiempo real vs el SLA estimado del plan del cliente.

---

## Módulo de Reportes Administrativos

Los reportes están pensados para que los administradores puedan analizar la actividad de los clientes. Todos los datos de clientes y planes se obtienen en tiempo real desde la API del Equipo 1.

---

### GET /reportes/planes-contratados

Muestra qué plan tiene contratado cada cliente, con su estado, créditos y tiempo de respuesta configurado.

**Respuesta:**
```json
[
  {
    "nombre_cliente": "Solange Asistente",
    "plan_actual": "Premium",
    "fecha_alta_plan": "2026-06-27",
    "estado_plan": "activo",
    "creditos_restantes": 100,
    "tiempo_respuesta_configurado": 4
  }
]
```

---

### GET /reportes/upgrades

Lista todas las solicitudes de cambio de plan (Upgrade), mostrando el plan anterior del cliente y el plan al que quiere cambiar.

**Respuesta:**
```json
[
  {
    "cliente_solicitante": "Cliente Demo",
    "plan_anterior": "Basico",
    "plan_solicitado": "Profesional",
    "fecha_solicitud": "2026-06-27T21:14:04",
    "estado_solicitud": "Pendiente",
    "motivo": "Quiero cambiar al plan Profesional para obtener mejor SLA"
  }
]
```

---

### GET /reportes/reclamos

Lista todas las solicitudes de tipo `Reclamo` o `Queja` con su estado, tiempo de respuesta y el consultor asignado si corresponde.

**Respuesta:**
```json
[
  {
    "cliente": "Franco Asistente",
    "fecha_reclamo": "2026-06-27T21:00:00",
    "tipo_reclamo": "Reclamo",
    "descripcion": "El módulo de descarga de reportes no funciona correctamente",
    "estado": "En Proceso",
    "tiempo_respuesta": null,
    "responsable_asignado": "Juan Pérez"
  }
]
```

---

### GET /reportes/modificaciones

Lista todas las solicitudes de tipo `Modificación` comparando el tiempo estimado (SLA) vs el tiempo real de resolución.

**Respuesta:**
```json
[
  {
    "cliente": "Solange Asistente",
    "servicio_contratado": "Premium",
    "tipo_modificacion": "Modificación",
    "fecha_ingreso": "2026-06-27T21:14:04",
    "estado_solicitud": "Resuelta",
    "tiempo_estimado": 4,
    "tiempo_real": 2
  }
]
```

---

### GET /reportes/actividad-clientes

Vista resumida de la actividad de cada cliente: cuántas solicitudes hizo, cuántos upgrades pidió y cuántos reclamos realizó.

**Respuesta:**
```json
[
  {
    "cliente": "Solange Asistente",
    "plan_actual": "Premium",
    "cantidad_solicitudes": 4,
    "cambios_plan_solicitados": 1,
    "reclamos_realizados": 0
  },
  {
    "cliente": "Franco Asistente",
    "plan_actual": "Profesional",
    "cantidad_solicitudes": 1,
    "cambios_plan_solicitados": 0,
    "reclamos_realizados": 1
  }
]
```

---

### POST /reportes/guardar — Guardar un reporte en el historial

Genera un reporte y lo guarda en el historial de reportes con el período y el administrador que lo emitió.

**Parámetros (query params):**
- `tipo_reporte` — uno de: `Planes Contratados`, `Upgrades`, `Reclamos`, `Modificaciones`, `Actividad Clientes`
- `periodo_abarcado` — período del reporte (ej: `Junio 2026`)
- `id_emisor` — ID del administrador que genera el reporte

**Ejemplo:**
```
POST /reportes/guardar?tipo_reporte=Reclamos&periodo_abarcado=Junio 2026&id_emisor=1
```

**Respuesta:**
```json
{
  "message": "Reporte consolidado e ingresado al historial con éxito.",
  "id_reporte": 1,
  "periodo": "Junio 2026",
  "tipo": "Reclamos"
}
```
