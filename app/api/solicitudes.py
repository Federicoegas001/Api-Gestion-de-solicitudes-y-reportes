from fastapi import APIRouter, HTTPException
from typing import List, Optional
from app.database import get_db_connection
from app.schemas.solicitud import SolicitudCreate, SolicitudResponse
from app.crud.crud_solicitud import (
    crear_solicitud,
    obtener_solicitud_por_id,
    obtener_solicitudes,
    actualizar_estado_solicitud,
    resolver_solicitud
)
from app.services import equipo1

# Declaramos el enrutador
router = APIRouter(prefix="/solicitudes", tags=["Solicitudes"])

@router.post("/", response_model=SolicitudResponse)
def api_crear_solicitud(solicitud: SolicitudCreate):
    """Crea una nueva solicitud de servicio (CU-01)"""
    conn = get_db_connection()
    try:
        # Validar si el cliente existe en la API del Equipo 1
        cliente = equipo1.get_cliente(solicitud.id_cliente)
        if not cliente:
            raise HTTPException(status_code=400, detail="El cliente especificado no existe.")

        # Si es un upgrade, validar que el plan solicitado exista en la API del Equipo 1
        if solicitud.id_plan is not None:
            plan = equipo1.get_plan(solicitud.id_plan)
            if not plan:
                raise HTTPException(status_code=400, detail="El plan especificado no existe.")

        return crear_solicitud(conn, solicitud)
    finally:
        conn.close()

@router.get("/", response_model=List[SolicitudResponse])
def api_listar_solicitudes(estado: Optional[str] = None):
    """Lista todas las solicitudes. Opcionalmente filtra por estado (Pendiente, Asignada, etc.)"""
    conn = get_db_connection()
    try:
        return obtener_solicitudes(conn, estado=estado)
    finally:
        conn.close()

@router.get("/{id_solicitud}", response_model=SolicitudResponse)
def api_obtener_solicitud(id_solicitud: int):
    """Obtiene el detalle de una solicitud específica (CU-05)"""
    conn = get_db_connection()
    try:
        sol = obtener_solicitud_por_id(conn, id_solicitud)
        if not sol:
            raise HTTPException(status_code=404, detail="Solicitud no encontrada.")
        return sol
    finally:
        conn.close()

@router.put("/{id_solicitud}/estado", response_model=SolicitudResponse)
def api_actualizar_estado(id_solicitud: int, nuevo_estado: str, id_consultor: Optional[int] = None):
    """Actualiza el estado de una solicitud y opcionalmente le asigna un consultor (CU-03)"""
    conn = get_db_connection()
    try:
        sol = obtener_solicitud_por_id(conn, id_solicitud)
        if not sol:
            raise HTTPException(status_code=404, detail="Solicitud no encontrada.")
        
        # Si se envía un consultor, validar que exista
        if id_consultor is not None:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM consultores WHERE id_consultor = ?", (id_consultor,))
            if not cursor.fetchone():
                raise HTTPException(status_code=400, detail="El consultor especificado no existe.")

        return actualizar_estado_solicitud(conn, id_solicitud, nuevo_estado, id_consultor)
    finally:
        conn.close()

@router.put("/{id_solicitud}/resolver", response_model=SolicitudResponse)
def api_resolver_solicitud(id_solicitud: int, tiempo_real: int):
    """Marca la solicitud como Resuelta y registra el tiempo real en horas (CU-04)"""
    conn = get_db_connection()
    try:
        sol = obtener_solicitud_por_id(conn, id_solicitud)
        if not sol:
            raise HTTPException(status_code=404, detail="Solicitud no encontrada.")
        
        return resolver_solicitud(conn, id_solicitud, tiempo_real)
    finally:
        conn.close()