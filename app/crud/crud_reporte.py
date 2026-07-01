import sqlite3
import json
from typing import List, Optional
from datetime import datetime
from app.services import equipo1


def _build_clientes_map() -> dict:
    """Descarga todos los clientes de Equipo 1 y los indexa por cliente_id."""
    clientes = equipo1.get_clientes()
    return {c["cliente_id"]: c for c in clientes}


def _build_planes_map() -> dict:
    """Descarga todos los planes de Equipo 1 y los indexa por plan_id."""
    planes = equipo1.get_planes()
    return {p["plan_id"]: p for p in planes}


def _nombre_cliente(cliente: dict) -> str:
    nombre = cliente.get("primer_nombre", "")
    apellido = cliente.get("apellido", "")
    return f"{nombre} {apellido}".strip() or f"Cliente {cliente.get('cliente_id')}"


# 1. Reporte de Planes Contratados por Cliente
def obtener_reporte_planes_contratados(conn: sqlite3.Connection) -> List[dict]:
    clientes = equipo1.get_clientes()
    planes_map = _build_planes_map()
    resultado = []
    for c in clientes:
        plan = planes_map.get(c.get("plan_id"), {})
        resultado.append({
            "nombre_cliente": _nombre_cliente(c),
            "plan_actual": plan.get("nombre_plan", "Sin plan"),
            "fecha_alta_plan": c.get("fecha_alta"),
            "estado_plan": c.get("estado"),
            "creditos_restantes": c.get("creditos"),
            "tiempo_respuesta_configurado": plan.get("tiempo_respuesta"),
        })
    return resultado


# 2. Reporte de Solicitudes de Cambio a Planes Superiores (Upgrade)
def obtener_reporte_upgrades(conn: sqlite3.Connection) -> List[dict]:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM solicitudes WHERE categoria = 'Upgrade'")
    solicitudes = [dict(r) for r in cursor.fetchall()]

    clientes_map = _build_clientes_map()
    planes_map = _build_planes_map()

    resultado = []
    for s in solicitudes:
        cliente = clientes_map.get(s["id_cliente"], {})
        plan_anterior = planes_map.get(cliente.get("plan_id"), {})
        plan_solicitado = planes_map.get(s.get("id_plan"), {})
        resultado.append({
            "cliente_solicitante": _nombre_cliente(cliente) if cliente else f"Cliente {s['id_cliente']}",
            "plan_anterior": plan_anterior.get("nombre_plan", "Desconocido"),
            "plan_solicitado": plan_solicitado.get("nombre_plan", "Desconocido"),
            "fecha_solicitud": s["fecha_creacion"],
            "estado_solicitud": s["estado"],
            "motivo": s["descripcion"],
        })
    return resultado


# 3. Reporte de Reclamos y Quejas de Clientes
def obtener_reporte_reclamos(conn: sqlite3.Connection) -> List[dict]:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM solicitudes WHERE categoria IN ('Reclamo', 'Queja')")
    solicitudes = [dict(r) for r in cursor.fetchall()]

    clientes_map = _build_clientes_map()

    resultado = []
    for s in solicitudes:
        cliente = clientes_map.get(s["id_cliente"], {})

        consultor = "Sin asignar"
        if s.get("id_consultor"):
            cursor.execute("SELECT nombre_consultor FROM consultores WHERE id_consultor = ?", (s["id_consultor"],))
            row = cursor.fetchone()
            if row:
                consultor = row["nombre_consultor"]

        resultado.append({
            "cliente": _nombre_cliente(cliente) if cliente else f"Cliente {s['id_cliente']}",
            "fecha_reclamo": s["fecha_creacion"],
            "tipo_reclamo": s["categoria"],
            "descripcion": s["descripcion"],
            "estado": s["estado"],
            "tiempo_respuesta": s["tiempo_real_resolucion"],
            "responsable_asignado": consultor,
        })
    return resultado


# 4. Reporte General de Solicitudes de Modificación
def obtener_reporte_modificaciones(conn: sqlite3.Connection) -> List[dict]:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM solicitudes WHERE categoria = 'Modificación'")
    solicitudes = [dict(r) for r in cursor.fetchall()]

    clientes_map = _build_clientes_map()
    planes_map = _build_planes_map()

    resultado = []
    for s in solicitudes:
        cliente = clientes_map.get(s["id_cliente"], {})
        plan = planes_map.get(cliente.get("plan_id"), {})
        resultado.append({
            "cliente": _nombre_cliente(cliente) if cliente else f"Cliente {s['id_cliente']}",
            "servicio_contratado": plan.get("nombre_plan", "Desconocido"),
            "tipo_modificacion": s["categoria"],
            "fecha_ingreso": s["fecha_creacion"],
            "estado_solicitud": s["estado"],
            "tiempo_estimado": s["tiempo_estimado_resolucion"],
            "tiempo_real": s["tiempo_real_resolucion"],
        })
    return resultado


# 5. Reporte de Actividad por Cliente
def obtener_reporte_actividad_clientes(conn: sqlite3.Connection) -> List[dict]:
    cursor = conn.cursor()
    clientes = equipo1.get_clientes()
    planes_map = _build_planes_map()

    resultado = []
    for c in clientes:
        cid = c["cliente_id"]
        plan = planes_map.get(c.get("plan_id"), {})

        cursor.execute("SELECT COUNT(*) as total FROM solicitudes WHERE id_cliente = ?", (cid,))
        total = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) as total FROM solicitudes WHERE id_cliente = ? AND categoria = 'Upgrade'", (cid,))
        upgrades = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) as total FROM solicitudes WHERE id_cliente = ? AND categoria IN ('Reclamo', 'Queja')", (cid,))
        reclamos = cursor.fetchone()["total"]

        resultado.append({
            "cliente": _nombre_cliente(c),
            "plan_actual": plan.get("nombre_plan", "Sin plan"),
            "cantidad_solicitudes": total,
            "cambios_plan_solicitados": upgrades,
            "reclamos_realizados": reclamos,
        })
    return resultado


# Función para registrar la generación del reporte en el historial
def guardar_reporte_generado(
    conn: sqlite3.Connection,
    tipo_reporte: str,
    periodo_abarcado: str,
    datos_reporte: List[dict],
    id_emisor: int
) -> int:
    cursor = conn.cursor()
    contenido_json = json.dumps(datos_reporte)
    query = """
        INSERT INTO reportes_generados (tipo_reporte, contenido, periodo_abarcado, id_emisor)
        VALUES (?, ?, ?, ?)
    """
    cursor.execute(query, (tipo_reporte, contenido_json, periodo_abarcado, id_emisor))
    conn.commit()
    return cursor.lastrowid
