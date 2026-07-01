from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ReporteBase(BaseModel):
    tipo_reporte: str
    contenido: str           # Guardaremos la estructura del reporte como texto o JSON estructurado
    periodo_abarcado: str     # Ej: "Junio 2026"
    observaciones: Optional[str] = None
    id_emisor: int            # ID del administrador que genera el reporte

# Datos necesarios para CREAR un reporte
class ReporteCreate(ReporteBase):
    pass

# Estructura del JSON que RETORNA la API al consultar un reporte
class ReporteResponse(ReporteBase):
    id_reporte: int
    fecha_generacion: datetime

    class Config:
        from_attributes = True