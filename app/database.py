import sqlite3
import os

DATABASE_NAME = "sql_app.db"
SCHEMA_FILE = "schema.sql"

def get_db_connection():
    """Retorna una conexión activa a la base de datos."""
    conn = sqlite3.connect(DATABASE_NAME)
    # Permite acceder a las columnas por su nombre de columna
    conn.row_factory = sqlite3.Row
    # Habilita el control de llaves foráneas en SQLite
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """Lee el archivo schema.sql y crea las tablas si no existen."""
    if os.path.exists(SCHEMA_FILE):
        with open(SCHEMA_FILE, "r", encoding="utf-8") as f:
            schema_sql = f.read()
        
        conn = get_db_connection()
        try:
            conn.executescript(schema_sql)
            conn.commit()
            print("Base de datos inicializada correctamente.")
        except Exception as e:
            print(f"Error al inicializar la base de datos: {e}")
        finally:
            conn.close()
    else:
        print(f"Error: No se encontró el archivo {SCHEMA_FILE}")