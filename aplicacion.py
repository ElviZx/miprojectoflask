from flask import Flask, render_template, jsonify, request
from Conexión.conexion import test_connection, ejecutar_consulta

app = Flask(__name__,
            template_folder='plantillas',
            static_folder='estático')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/test_db')
def test_db_route():
    """Ruta para probar la conexión a la base de datos"""
    if test_connection():
        return jsonify({
            "status": "success", 
            "message": "Conexión a MySQL exitosa"
        })
    else:
        return jsonify({
            "status": "error",
            "message": "Error al conectar con MySQL"
        }), 500

@app.route('/crear-tabla-usuarios')
def crear_tabla_usuarios():
    """Ruta para crear tabla de usuarios de ejemplo"""
    query = """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(100) NOT NULL,
        email VARCHAR(100) UNIQUE NOT NULL,
        fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """
    
    resultado = ejecutar_consulta(query)
    if resultado is not None:
        return jsonify({
            "status": "success",
            "message": "Tabla 'usuarios' creada exitosamente"
        })
    else:
        return jsonify({
            "status": "error",
            "message": "Error al crear la tabla"
        }), 500

@app.route('/agregar-usuario', methods=['POST'])
def agregar_usuario():
    """Ruta para agregar un usuario a la base de datos"""
    try:
        data = request.get_json()
        nombre = data.get('nombre')
        email = data.get('email')
        
        query = "INSERT INTO usuarios (nombre, email) VALUES (%s, %s)"
        params = (nombre, email)
        
        resultado = ejecutar_consulta(query, params)
        
        if resultado and resultado > 0:
            return jsonify({
                "status": "success",
                "message": "Usuario agregado exitosamente",
                "id": resultado
            })
        else:
            return jsonify({
                "status": "error",
                "message": "Error al agregar usuario"
            }), 500
            
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Error: {str(e)}"
        }), 500

@app.route('/usuarios')
def obtener_usuarios():
    """Ruta para obtener todos los usuarios"""
    query = "SELECT * FROM usuarios"
    usuarios = ejecutar_consulta(query)
    
    if usuarios is not None:
        # Convertir resultados a lista de diccionarios
        usuarios_list = []
        for usuario in usuarios:
            usuarios_list.append({
                'id': usuario[0],
                'nombre': usuario[1],
                'email': usuario[2],
                'fecha_creacion': usuario[3]
            })
        
        return jsonify({
            "status": "success",
            "usuarios": usuarios_list
        })
    else:
        return jsonify({
            "status": "error",
            "message": "Error al obtener usuarios"
        }), 500

if __name__ == '__main__':
    print("Iniciando aplicación Flask...")
    print("Probando conexión a MySQL...")
    test_connection()
    
    app.run(debug=True, host='localhost', port=5000)