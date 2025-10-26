from flask import Flask, render_template, request, jsonify
import mysql.connector
import random
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

def get_db_connection():
    """Crear conexión a la base de datos MySQL usando mysql.connector"""
    return mysql.connector.connect(
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DB,
        port=Config.MYSQL_PORT
    )

@app.route("/")
def index():
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM items")
    items = cur.fetchall()
    cur.close()
    conn.close()

    # Si está vacío, genera algunos números aleatorios
    if not items:
        nums = [random.randint(1, 99) for _ in range(6)]
        conn = get_db_connection()
        cur = conn.cursor()
        for n in nums:
            cur.execute("INSERT INTO items (valor) VALUES (%s)", [n])
        conn.commit()
        cur.close()
        conn.close()
        
        # Recargar los items después de insertarlos
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM items")
        items = cur.fetchall()
        cur.close()
        conn.close()

    return render_template("index.html", items=items)

@app.route("/ordenar", methods=["POST"])
def ordenar():
    """Endpoint para manejar el reordenamiento de items con validación automática"""
    item_ids = request.form.getlist("item")
    
    if not item_ids:
        return render_template("components/columna.html", items=[], columna="pendiente")
    
    # Actualizar el orden en la base de datos en una sola transacción
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Preparar los datos para actualización masiva
        update_data = [(index, int(item_id)) for index, item_id in enumerate(item_ids)]
        
        # Actualizar todas las posiciones de una vez
        cur.executemany("UPDATE items SET orden=%s WHERE id=%s", update_data)
        conn.commit()
        
        # Obtener los items actualizados ordenados por posición
        cur_dict = conn.cursor(dictionary=True)
        cur_dict.execute("SELECT * FROM items WHERE columna='pendiente' ORDER BY orden ASC")
        items = cur_dict.fetchall()
        cur_dict.close()
        
    except Exception as e:
        conn.rollback()
        print(f"Error al actualizar orden: {e}")
        items = []
    finally:
        cur.close()
        conn.close()
    
    # Validar automáticamente el orden después del movimiento
    validacion = validar_orden()
    
    return render_template("components/columna_con_validacion.html", 
                         items=items, 
                         columna="pendiente",
                         validacion=validacion)

@app.route("/mover", methods=["POST"])
def mover():
    item_id = request.form.get("id")
    nueva_columna = request.form.get("columna")

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE items SET columna=%s WHERE id=%s", (nueva_columna, item_id))
    conn.commit()
    cur.close()
    conn.close()

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM items WHERE columna=%s", [nueva_columna])
    items = cur.fetchall()
    cur.close()
    conn.close()

    return render_template("components/columna.html", items=items, columna=nueva_columna)

@app.route("/nuevos-numeros")
def nuevos_numeros():
    """Generar nuevos números aleatorios y limpiar la base de datos"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Limpiar la tabla
        cur.execute("DELETE FROM items")
        
        # Generar nuevos números aleatorios
        nums = [random.randint(1, 99) for _ in range(6)]
        
        # Insertar los nuevos números
        for i, n in enumerate(nums):
            cur.execute("INSERT INTO items (valor, columna, orden) VALUES (%s, %s, %s)", 
                       (n, 'pendiente', i))
        
        conn.commit()
        
        # Obtener los items actualizados
        cur_dict = conn.cursor(dictionary=True)
        cur_dict.execute("SELECT * FROM items WHERE columna='pendiente' ORDER BY orden ASC")
        items = cur_dict.fetchall()
        cur_dict.close()
        
    except Exception as e:
        conn.rollback()
        print(f"Error al generar nuevos números: {e}")
        items = []
    finally:
        cur.close()
        conn.close()
    
    return render_template("components/contenedor_numeros.html", items=items, columna="pendiente")

def validar_orden():
    """Función para validar si los números están ordenados correctamente"""
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT valor FROM items WHERE columna='pendiente' ORDER BY orden ASC")
    data = cur.fetchall()
    cur.close()
    conn.close()

    if not data:
        return {"correcto": False, "mostrar": False, "mensaje": "", "orden": []}

    orden_actual = [d["valor"] for d in data]
    orden_desc = sorted(orden_actual, reverse=True)  # Mayor a menor
    orden_asc = sorted(orden_actual)  # Menor a mayor
    
    # Verificar si está ordenado de alguna manera
    es_desc = orden_actual == orden_desc
    es_asc = orden_actual == orden_asc
    
    if es_desc:
        mensaje = "¡Perfecto! Números ordenados de mayor a menor"
        correcto = True
        mostrar = True
        orden_correcto = orden_desc
    elif es_asc:
        mensaje = "¡Excelente! Números ordenados de menor a mayor"
        correcto = True
        mostrar = True
        orden_correcto = orden_asc
    else:
        # No mostrar nada cuando el orden es incorrecto
        mensaje = ""
        correcto = False
        mostrar = False
        orden_correcto = orden_desc
    
    return {
        "correcto": correcto, 
        "mostrar": mostrar,
        "orden": orden_actual, 
        "orden_correcto": orden_correcto,
        "mensaje": mensaje
    }

# Para poder acceder a la app desde cualquier dispositivo en la red
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5002)
