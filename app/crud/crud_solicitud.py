import sqlite3
from datetime import datetime
from typing import List, Optional
from app.schemas.solicitud import SolicitudCreate
from app.services import equipo1

def obtener_sla_cliente(id_cliente: int) -> int:
    """Obtiene el tiempo de respuesta SLA del plan del cliente desde la API del Equipo 1."""
    cliente = equipo1.get_cliente(id_cliente)
    if cliente and cliente.get("plan_id"):
        plan = equipo1.get_plan(cliente["plan_id"])
        if plan and plan.get("tiempo_respuesta"):
            return int(plan["tiempo_respuesta"])
    return 48  # SLA por defecto si no se puede consultar

def crear_solicitud(conn: sqlite3.Connection, solicitud: SolicitudCreate) -> dict:
    """Inserta una nueva solicitud en la base de datos aplicando la lógica de SLA."""
    cursor = conn.cursor()

    # 1. Obtener el SLA del plan real del cliente desde la API del Equipo 1
    tiempo_sla = obtener_sla_cliente(solicitud.id_cliente)
    
    # 2. Insertar la solicitud con SQL directo
    query = """
        INSERT INTO solicitudes (
            descripcion, categoria, id_cliente, id_plan, 
            estado, prioridad, tiempo_estimado_resolucion
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    valores = (
        solicitud.descripcion,
        solicitud.categoria,
        solicitud.id_cliente,
        solicitud.id_plan,
        "Pendiente",      # Estado inicial
        "Media",           # Prioridad por defecto
        tiempo_sla        # Tiempo SLA calculado
    )
    
    cursor.execute(query, valores)
    conn.commit()
    
    # Obtener el ID que se le asignó automáticamente a la solicitud
    id_generado = cursor.lastrowid
    
    # Retornar la solicitud recién creada
    return obtener_solicitud_por_id(conn, id_generado)

def obtener_solicitud_por_id(conn: sqlite3.Connection, id_solicitud: int) -> Optional[dict]:
    """Busca una solicitud específica en la base de datos."""
    cursor = conn.cursor()
    query = "SELECT * FROM solicitudes WHERE id_solicitud = ?"
    cursor.execute(query, (id_solicitud,))
    row = cursor.fetchone()
    if row:
        return dict(row)
    return None

def obtener_solicitudes(conn: sqlite3.Connection, estado: Optional[str] = None) -> List[dict]:
    """Lista todas las solicitudes, con opción de filtrar por su estado."""
    cursor = conn.cursor()
    if estado:
        query = "SELECT * FROM solicitudes WHERE estado = ?"
        cursor.execute(query, (estado,))
    else:
        query = "SELECT * FROM solicitudes"
        cursor.execute(query)
    
    rows = cursor.fetchall()
    return [dict(row) for row in rows]

def actualizar_estado_solicitud(
    conn: sqlite3.Connection, 
    id_solicitud: int, 
    nuevo_estado: str,
    id_consultor: Optional[int] = None
) -> Optional[dict]:
    """Actualiza el estado de una solicitud (Flujo de estados del CU-03 y CU-04)."""
    cursor = conn.cursor()
    
    # Armamos la consulta dinámica según si se asigna consultor o no
    if id_consultor is not None:
        query = """
            UPDATE solicitudes 
            SET estado = ?, id_consultor = ? 
            WHERE id_solicitud = ?
        """
        valores = (nuevo_estado, id_consultor, id_solicitud)
    else:
        query = """
            UPDATE solicitudes 
            SET estado = ? 
            WHERE id_solicitud = ?
        """
        valores = (nuevo_estado, id_solicitud)
        
    cursor.execute(query, valores)
    conn.commit()
    
    return obtener_solicitud_por_id(conn, id_solicitud)

def resolver_solicitud(
    conn: sqlite3.Connection, 
    id_solicitud: int, 
    tiempo_real: int
) -> Optional[dict]:
    """Marca la solicitud como Resuelta y guarda el tiempo real transcurrido."""
    cursor = conn.cursor()
    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    query = """
        UPDATE solicitudes 
        SET estado = 'Resuelta', tiempo_real_resolucion = ?, fecha_resolucion = ?
        WHERE id_solicitud = ?
    """
    cursor.execute(query, (tiempo_real, fecha_actual, id_solicitud))
    conn.commit()
    
    return obtener_solicitud_por_id(conn, id_solicitud)