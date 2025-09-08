from flask import Flask, render_template, request, jsonify
import json
import csv
import os
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Configuración
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TXT_FILE = os.path.join(BASE_DIR, 'data', 'productos.txt')
JSON_FILE = os.path.join(BASE_DIR, 'data', 'productos.json')
CSV_FILE = os.path.join(BASE_DIR, 'data', 'productos.csv')
DB_FILE = os.path.join(BASE_DIR, 'data', 'productos.db')

# Crear directorio data si no existe
os.makedirs(os.path.join(BASE_DIR, 'data'), exist_ok=True)

# Función para inicializar la base de datos
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS productos
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 nombre TEXT NOT NULL,
                 precio REAL NOT NULL,
                 cantidad INTEGER NOT NULL,
                 fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

# Ruta principal
@app.route('/')
def index():
    return render_template('index.html')

# ==================== PERSISTENCIA CON ARCHIVO TXT ====================
@app.route('/agregar_txt', methods=['POST'])
def agregar_producto_txt():
    nombre = request.form['nombre']
    precio = request.form['precio']
    cantidad = request.form['cantidad']
    
    # Escribir en archivo TXT
    with open(TXT_FILE, 'a') as f:
        f.write(f"{nombre},{precio},{cantidad},{datetime.now()}\n")
    
    return "Producto agregado en TXT correctamente"

@app.route('/leer_txt')
def leer_productos_txt():
    productos = []
    try:
        with open(TXT_FILE, 'r') as f:
            for linea in f:
                datos = linea.strip().split(',')
                if len(datos) >= 3:
                    productos.append({
                        'nombre': datos[0],
                        'precio': datos[1],
                        'cantidad': datos[2],
                        'fecha': datos[3] if len(datos) > 3 else 'N/A'
                    })
    except FileNotFoundError:
        pass
    
    return render_template('productos.html', productos=productos, tipo='TXT')

# ==================== PERSISTENCIA CON ARCHIVO JSON ====================
@app.route('/agregar_json', methods=['POST'])
def agregar_producto_json():
    nombre = request.form['nombre']
    precio = request.form['precio']
    cantidad = request.form['cantidad']
    
    # Leer datos existentes
    try:
        with open(JSON_FILE, 'r') as f:
            productos = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        productos = []
    
    # Agregar nuevo producto
    nuevo_producto = {
        'nombre': nombre,
        'precio': float(precio),
        'cantidad': int(cantidad),
        'fecha_creacion': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    productos.append(nuevo_producto)
    
    # Escribir datos actualizados
    with open(JSON_FILE, 'w') as f:
        json.dump(productos, f, indent=4)
    
    return "Producto agregado en JSON correctamente"

@app.route('/leer_json')
def leer_productos_json():
    try:
        with open(JSON_FILE, 'r') as f:
            productos = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        productos = []
    
    return render_template('productos.html', productos=productos, tipo='JSON')

# ==================== PERSISTENCIA CON ARCHIVO CSV ====================
@app.route('/agregar_csv', methods=['POST'])
def agregar_producto_csv():
    nombre = request.form['nombre']
    precio = request.form['precio']
    cantidad = request.form['cantidad']
    
    # Verificar si el archivo existe para escribir los headers
    file_exists = os.path.isfile(CSV_FILE)
    
    with open(CSV_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['Nombre', 'Precio', 'Cantidad', 'Fecha'])
        writer.writerow([nombre, precio, cantidad, datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    
    return "Producto agregado en CSV correctamente"

@app.route('/leer_csv')
def leer_productos_csv():
    productos = []
    try:
        with open(CSV_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                productos.append(row)
    except FileNotFoundError:
        pass
    
    return render_template('productos.html', productos=productos, tipo='CSV')

# ==================== PERSISTENCIA CON SQLite ====================
@app.route('/agregar_db', methods=['POST'])
def agregar_producto_db():
    nombre = request.form['nombre']
    precio = request.form['precio']
    cantidad = request.form['cantidad']
    
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO productos (nombre, precio, cantidad) VALUES (?, ?, ?)",
              (nombre, precio, cantidad))
    conn.commit()
    conn.close()
    
    return "Producto agregado en base de datos correctamente"

@app.route('/leer_db')
def leer_productos_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM productos")
    rows = c.fetchall()
    
    productos = []
    for row in rows:
        productos.append({
            'id': row['id'],
            'nombre': row['nombre'],
            'precio': row['precio'],
            'cantidad': row['cantidad'],
            'fecha_creacion': row['fecha_creacion']
        })
    
    conn.close()
    return render_template('productos.html', productos=productos, tipo='Base de Datos')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)