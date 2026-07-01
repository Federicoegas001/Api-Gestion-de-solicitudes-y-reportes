from fastapi import FastAPI
from app.database import init_db
from app.api.solicitudes import router as solicitudes_router
from app.api.reportes import router as reportes_router

# Inicializar base de datos y crear tablas físicas si no existen
init_db()

app = FastAPI(
    title="Gestión de Solicitudes y Reportes API (SQL Directo)",
    description="Backend con SQL nativo para la gestión de solicitudes y reportes de la Consultora Tech Solutions",
    version="1.0.0"
)

# Incluir las ventanillas en la app de FastAPI
app.include_router(solicitudes_router)
app.include_router(reportes_router)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "API de Gestión de Solicitudes y Reportes corriendo correctamente.",
        "documentation": "/docs"
    }