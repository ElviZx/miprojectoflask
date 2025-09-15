import mysql.connector
from mysql.connector import Error
import os

class DatabaseConnection:
    def __init__(self):
        self.connection = None
    
    def get_connection(self):
        try:
            self.connection = mysql.connector.connect(
                host='localhost',
                database='desarrollo_web',
                user='flask_user',      # Cambia si usas root
                password='password123',  # Cambia por tu password
                port=3306
            )
            return self.connection
        except Error as e:
            print(f"Error al conectar a MySQL: {e}")
            return None
    
    def close_connection(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Conexión cerrada")

def test_connection():
    """Función para probar la conexión a la base de datos"""
    db = DatabaseConnection()
    connection = db.get_connection()
    
    if connection and connection.is_connected():
        print("✅ Conexión exitosa a MySQL")
        db_info = connection.get_server_info()
        print(f"Versión de MySQL: {db_info}")
        
        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE();")
        database_name = cursor.fetchone()
        print(f"Base de datos: {database_name[0]}")
        
        cursor.close()
        db.close_connection()
        return True
    else:
        print("❌ Error de conexión a MySQL")
        return False

def ejecutar_consulta(query, params=None):
    """Función para ejecutar consultas SQL"""
    db = DatabaseConnection()
    connection = db.get_connection()
    
    if connection:
        try:
            cursor = connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Para SELECT retornar resultados
            if query.strip().upper().startswith('SELECT'):
                resultados = cursor.fetchall()
                cursor.close()
                db.close_connection()
                return resultados
            else:
                # Para INSERT, UPDATE, DELETE
                connection.commit()
                cursor.close()
                db.close_connection()
                return cursor.rowcount
                
        except Error as e:
            print(f"Error en consulta: {e}")
            return None
    else:
        return None