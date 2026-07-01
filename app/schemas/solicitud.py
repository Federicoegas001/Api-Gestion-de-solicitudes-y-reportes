from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# Clase base con los datos comunes de una solicitud
class SolicitudBase(BaseModel):
    descripcion: str = Field(..., min_length=5, description="Descripción detallada de la solicitud")
    categoria: str = Field(..., description="Categoría de la solicitud (Modificación, Reclamo, Upgrade, etc.)")
    id_cliente: int = Field(..., description="ID del cliente que realiza la solicitud")
    id_plan: Optional[int] = Field(None, description="ID del plan asociado (requerido para solicitudes de Upgrade)")

# Datos necesarios para CREAR una solicitud (cuando el cliente la envía)
class SolicitudCreate(SolicitudBase):
    pass

# Estructura del JSON que RETORNA la API al consultar una solicitud
class SolicitudResponse(SolicitudBase):
    id_solicitud: int
    estado: str
    prioridad: str
    fecha_creacion: datetime
    fecha_resolucion: Optional[datetime] = None
    tiempo_estimado_resolucion: Optional[int] = None  # En horas (SLA)
    tiempo_real_resolucion: Optional[int] = None      # En horas
    id_consultor: Optional[int] = None

    class Config:
        # Permite que Pydantic lea los datos si provienen de un objeto de base de datos
        from_attributes = True