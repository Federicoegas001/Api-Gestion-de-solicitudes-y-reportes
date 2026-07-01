-- Habilitar claves foráneas en SQLite
PRAGMA foreign_keys = ON;
-- Nota: clientes y planes NO se modelan acá. Son entidades propias de la API
-- del Equipo 1 (api_tech_solutions) y se consumen en tiempo real vía HTTP
-- (ver app/services/equipo1.py). id_cliente / id_plan abajo son solo el ID
-- remoto, sin FK local, para evitar datos duplicados/desincronizados.
-- 1. Tabla de Consultores
CREATE TABLE IF NOT EXISTS consultores (
    id_consultor INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_consultor VARCHAR(100) NOT NULL,
    email_consultor VARCHAR(100) UNIQUE NOT NULL,
    telefono_consultor VARCHAR(20)
);
-- 2. Tabla de Administradores
CREATE TABLE IF NOT EXISTS administradores (
    id_admin INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(50) NOT NULL,
    apellido VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    contrasena VARCHAR(255) NOT NULL,
    rol VARCHAR(50) DEFAULT 'admin',
    estado VARCHAR(20) DEFAULT 'activo'
);
-- 3. Tabla de Solicitudes (La principal)
CREATE TABLE IF NOT EXISTS solicitudes (
    id_solicitud INTEGER PRIMARY KEY AUTOINCREMENT,
    descripcion TEXT NOT NULL,
    estado VARCHAR(50) DEFAULT 'Pendiente',            -- Pendiente, Asignada, En Proceso, Resuelta, Cerrada
    categoria VARCHAR(50) NOT NULL,                    -- Modificación, Reclamo, Upgrade, etc.
    prioridad VARCHAR(50) DEFAULT 'Media',             -- Alta, Media, Baja
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_resolucion TIMESTAMP,
    tiempo_estimado_resolucion INTEGER,                -- En horas (SLA)
    tiempo_real_resolucion INTEGER,                    -- En horas
    id_cliente INTEGER NOT NULL,                       -- ID remoto (API Equipo 1), sin FK local
    id_consultor INTEGER,
    id_plan INTEGER,                                   -- ID remoto (API Equipo 1), sin FK local
    FOREIGN KEY (id_consultor) REFERENCES consultores(id_consultor)
);
-- 4. Tabla de Reportes Generados
CREATE TABLE IF NOT EXISTS reportes_generados (
    id_reporte INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo_reporte VARCHAR(100) NOT NULL,                -- Ej: "Planes Contratados"
    contenido TEXT NOT NULL,                           -- JSON o reporte en formato texto
    fecha_generacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    periodo_abarcado VARCHAR(50) NOT NULL,             -- Ej: "Mayo 2026"
    observaciones TEXT,
    id_emisor INTEGER NOT NULL,
    FOREIGN KEY (id_emisor) REFERENCES administradores(id_admin)
);