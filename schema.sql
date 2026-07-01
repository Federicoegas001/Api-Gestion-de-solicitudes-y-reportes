-- Habilitar claves foráneas en SQLite
PRAGMA foreign_keys = ON;
-- 1. Tabla de Planes
CREATE TABLE IF NOT EXISTS planes (
    id_plan INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(50) UNIQUE NOT NULL,      -- Básico, Profesional, Premium
    costo REAL NOT NULL,
    descripcion TEXT,
    categoria VARCHAR(50)                     -- Ej: SLA o tipos de servicios
);
-- 2. Tabla de Clientes
CREATE TABLE IF NOT EXISTS clientes (
    id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
    dni VARCHAR(20) UNIQUE NOT NULL,
    nombre_apellido VARCHAR(100) NOT NULL,
    telefono VARCHAR(20),
    email VARCHAR(100) UNIQUE NOT NULL,
    id_plan INTEGER,
    fecha_alta_plan DATE,
    estado_plan VARCHAR(20) DEFAULT 'activo', -- activo, suspendido, vencido
    creditos_restantes INTEGER DEFAULT 0,
    FOREIGN KEY (id_plan) REFERENCES planes(id_plan)
);
-- 3. Tabla de Consultores
CREATE TABLE IF NOT EXISTS consultores (
    id_consultor INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_consultor VARCHAR(100) NOT NULL,
    email_consultor VARCHAR(100) UNIQUE NOT NULL,
    telefono_consultor VARCHAR(20)
);
-- 4. Tabla de Administradores
CREATE TABLE IF NOT EXISTS administradores (
    id_admin INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(50) NOT NULL,
    apellido VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    contrasena VARCHAR(255) NOT NULL,
    rol VARCHAR(50) DEFAULT 'admin',
    estado VARCHAR(20) DEFAULT 'activo'
);
-- 5. Tabla de Solicitudes (La principal)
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
    id_cliente INTEGER NOT NULL,
    id_consultor INTEGER,
    id_plan INTEGER,                                   -- Plan al que aplica (ej: en solicitud de Upgrade)
    FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente),
    FOREIGN KEY (id_consultor) REFERENCES consultores(id_consultor),
    FOREIGN KEY (id_plan) REFERENCES planes(id_plan)
);
-- 6. Tabla de Reportes Generados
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