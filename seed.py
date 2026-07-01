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

        # Nota: clientes y planes no se siembran acá. Son datos reales que vienen
        # de la API del Equipo 1 (api_tech_solutions), que debe estar corriendo y
        # con su propio seed.py ejecutado. Los id_cliente / id_plan usados abajo
        # corresponden al orden en que ese seed los crea:
        #   planes:   1=Basico, 2=Profesional, 3=Premium
        #   clientes: 1=cliente@example.com, 2=franco@example.com, 3=solange@example.com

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
            # 1. Una solicitud de Upgrade (a Profesional) de Solange Asistente (id_cliente 3, API Equipo 1)
            (1, 'Solicito cambio a plan Profesional para obtener más créditos', 'Upgrade', 'Pendiente', '2026-06-15 10:00:00', 3, None, 2),
            # 2. Un Reclamo asignado a Juan Pérez de Franco Asistente (id_cliente 2, API Equipo 1)
            (2, 'El módulo de descargas de reportes arroja error 500', 'Reclamo', 'En Proceso', '2026-06-18 09:00:00', 2, 1, None),
            # 3. Una solicitud de Modificación ya Resuelta por Ana Gómez para Cliente Demo (id_cliente 1, API Equipo 1)
            (3, 'Modificar la fecha de la reunión semanal al día Jueves', 'Modificación', 'Resuelta', '2026-06-19 14:00:00', 1, 2, 3)
        ]
        # Para la tercera solicitud (resuelta), actualizaremos sus datos de resolución por separado
        cursor.executemany("""
            INSERT INTO solicitudes (id_solicitud, descripcion, categoria, estado, fecha_creacion, id_cliente, id_consultor, id_plan)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, solicitudes)

        # Actualizamos los SLA y tiempos de la solicitud resuelta (id 3) a mano, como ejemplo (valores ilustrativos)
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