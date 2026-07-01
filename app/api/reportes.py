from fastapi import APIRouter, HTTPException
from typing import List, Any
from app.database import get_db_connection
from app.crud.crud_reporte import (
    obtener_reporte_planes_contratados,
    obtener_reporte_upgrades,
    obtener_reporte_reclamos,
    obtener_reporte_modificaciones,
    obtener_reporte_actividad_clientes,
    guardar_reporte_generado
)

router = APIRouter(prefix="/reportes", tags=["Reportes Administrativos"])

@router.get("/planes-contratados")
def api_reporte_planes():
    """Genera el reporte de planes activos contratados por cliente."""
    conn = get_db_connection()
    try:
        return obtener_reporte_planes_contratados(conn)
    finally:
        conn.close()

@router.get("/upgrades")
def api_reporte_upgrades():
    """Genera el reporte de solicitudes de cambio a planes superiores."""
    conn = get_db_connection()
    try:
        return obtener_reporte_upgrades(conn)
    finally:
        conn.close()

@router.get("/reclamos")
def api_reporte_reclamos():
    """Genera el reporte de quejas y reclamos con estado y tiempos de respuesta."""
    conn = get_db_connection()
    try:
        return obtener_reporte_reclamos(conn)
    finally:
        conn.close()

@router.get("/modificaciones")
def api_reporte_modificaciones():
    """Genera el reporte de solicitudes de modificación de servicios (SLA)."""
    conn = get_db_connection()
    try:
        return obtener_reporte_modificaciones(conn)
    finally:
        conn.close()

@router.get("/actividad-clientes")
def api_reporte_actividad():
    """Genera la métrica resumida de actividad por cliente."""
    conn = get_db_connection()
    try:
        return obtener_reporte_actividad_clientes(conn)
    finally:
        conn.close()

@router.post("/guardar")
def api_guardar_reporte(tipo_reporte: str, periodo_abarcado: str, id_emisor: int):
    """
    Genera un reporte y lo guarda en el historial de reportes.
    Tipos permitidos: 'Planes Contratados', 'Upgrades', 'Reclamos', 'Modificaciones', 'Actividad Clientes'
    """
    conn = get_db_connection()
    try:
        # Validar emisor
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM administradores WHERE id_admin = ?", (id_emisor,))
        if not cursor.fetchone():
            raise HTTPException(status_code=400, detail="El administrador emisor no existe.")

        # Obtener los datos según el tipo
        if tipo_reporte == "Planes Contratados":
            datos = obtener_reporte_planes_contratados(conn)
        elif tipo_reporte == "Upgrades":
            datos = obtener_reporte_upgrades(conn)
        elif tipo_reporte == "Reclamos":
            datos = obtener_reporte_reclamos(conn)
        elif tipo_reporte == "Modificaciones":
            datos = obtener_reporte_modificaciones(conn)
        elif tipo_reporte == "Actividad Clientes":
            datos = obtener_reporte_actividad_clientes(conn)
        else:
            raise HTTPException(status_code=400, detail="Tipo de reporte inválido.")

        id_reporte = guardar_reporte_generado(conn, tipo_reporte, periodo_abarcado, datos, id_emisor)
        return {
            "message": "Reporte consolidado e ingresado al historial con éxito.",
            "id_reporte": id_reporte,
            "periodo": periodo_abarcado,
            "tipo": tipo_reporte
        }
    finally:
        conn.close()