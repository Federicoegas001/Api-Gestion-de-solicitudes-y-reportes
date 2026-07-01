import sqlite3
from datetime import datetime

DATABASE_NAME = "sql_app.db"

def cargar_datos_prueba():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    
    try:
        print("Limpiando datos anteriores...")
        cursor.execute("DELETE FROM reportes_generados;")
        cursor.execute("DELETE FROM solicitudes;")
        cursor.execute("DELETE FROM administradores;")
        cursor.execute("DELETE FROM consultores;")
        cursor.execute("DELETE FROM clientes;")
        cursor.execute("DELETE FROM planes;")
        
        print("Insertando Planes...")
        planes = [
            (1, 'Básico', 2000.00, 'Plan inicial con soporte estándar', 'Básico (SLA 48hs)'),
            (2, 'Profesional', 5000.00, 'Plan recomendado para empresas medianas', 'Profesional (SLA 24hs)'),
            (3, 'Premium', 10000.00, 'SLA prioritario y atención personalizada', 'Premium (SLA 4hs)')
        ]
        cursor.executemany("INSERT INTO planes (id_plan, nombre, costo, descripcion, categoria) VALUES (?, ?, ?, ?, ?)", planes)
        
        print("Insertando Clientes...")
        clientes = [
            (1, '35123456', 'Mariana Díaz', '+54 911 2222 3333', 'mariana@ejemplo.com', 3, '2025-01-10', 'activo', 15),
            (2, '38765432', 'Gustavo Coria', '+54 911 4444 5555', 'gustavo@ejemplo.com', 2, '2025-02-15', 'activo', 5),
            (3, '40123987', 'Carlos Pérez', '+54 911 6666 7777', 'carlos@ejemplo.com', 1, '2025-03-20', 'activo', 0)
        ]
        cursor.executemany("""
            INSERT INTO clientes (id_cliente, dni, nombre_apellido, telefono, email, id_plan, fecha_alta_plan, estado_plan, creditos_restantes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, clientes)
        
        print("Insertando Consultores...")
        consultores = [
            (1, 'Juan Pérez', 'juan@consultora.com', '11223344'),
            (2, 'Ana Gómez', 'ana@consultora.com', '55667788')
        ]
        cursor.executemany("INSERT INTO consultores (id_consultor, nombre_consultor, email_consultor, telefono_consultor) VALUES (?, ?, ?, ?)", consultores)
        
        print("Insertando Administradores...")
        administradores = [
            (1, 'Tobías', 'Vitale', 'tobias@admin.com', 'admin123', 'admin', 'activo')
        ]
        cursor.executemany("INSERT INTO administradores (id_admin, nombre, apellido, email, contrasena, rol, estado) VALUES (?, ?, ?, ?, ?, ?, ?)", administradores)
        
        print("Insertando Solicitudes históricas...")
        solicitudes = [
            # 1. Una solicitud de Upgrade (de Básico a Profesional) de Carlos Pérez
            (1, 'Solicito cambio a plan Profesional para obtener más créditos', 'Upgrade', 'Pendiente', '2026-06-15 10:00:00', 3, None, 2),
            # 2. Un Reclamo asignado a Juan Pérez de Gustavo Coria
            (2, 'El módulo de descargas de reportes arroja error 500', 'Reclamo', 'En Proceso', '2026-06-18 09:00:00', 2, 1, None),
            # 3. Una solicitud de Modificación ya Resuelta por Ana Gómez para Mariana Díaz (Premium, SLA de 4 horas)
            (3, 'Modificar la fecha de la reunión semanal al día Jueves', 'Modificación', 'Resuelta', '2026-06-19 14:00:00', 1, 2, 3)
        ]
        # Para la tercera solicitud (resuelta), actualizaremos sus datos de resolución por separado
        cursor.executemany("""
            INSERT INTO solicitudes (id_solicitud, descripcion, categoria, estado, fecha_creacion, id_cliente, id_consultor, id_plan)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, solicitudes)
        
        # Actualizamos los SLA y tiempos de la solicitud resuelta (id 3)
        # Como Mariana Díaz es Premium, su SLA estimado es de 4 horas. Imaginemos que se resolvió en 2 horas.
        cursor.execute("""
            UPDATE solicitudes 
            SET tiempo_estimado_resolucion = 4, 
                tiempo_real_resolucion = 2, 
                fecha_resolucion = '2026-06-19 16:00:00', 
                prioridad = 'Alta' 
            WHERE id_solicitud = 3
        """)
        
        # Para la solicitud 2, calculamos SLA Profesional (24 horas)
        cursor.execute("UPDATE solicitudes SET tiempo_estimado_resolucion = 24, prioridad = 'Alta' WHERE id_solicitud = 2")
        
        # Para la solicitud 1, calculamos SLA Básico (48 horas)
        cursor.execute("UPDATE solicitudes SET tiempo_estimado_resolucion = 48, prioridad = 'Media' WHERE id_solicitud = 1")
        
        conn.commit()
        print("¡Base de datos populada con éxito!")
        
    except Exception as e:
        conn.rollback()
        print(f"Error al cargar datos: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    cargar_datos_prueba()