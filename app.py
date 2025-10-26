from flask import Flask, render_template, request, jsonify
import mysql.connector
import random
import string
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

def get_items_from_table(table_name, columna='pendiente'):
    """Función genérica para obtener items de cualquier tabla"""
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(f"SELECT * FROM {table_name} WHERE columna=%s ORDER BY orden ASC", [columna])
    items = cur.fetchall()
    cur.close()
    conn.close()
    return items

def generate_random_items(table_name, item_type='numeros', count=10):
    """Función genérica para generar items aleatorios"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Limpiar la tabla
        cur.execute(f"DELETE FROM {table_name}")
        
        if item_type == 'numeros':
            # Generar números aleatorios
            items = [random.randint(1, 99) for _ in range(count)]
        elif item_type == 'letras':
            # Generar letras aleatorias
            items = [random.choice(string.ascii_uppercase) for _ in range(count)]
        
        # Insertar los nuevos items
        for i, item in enumerate(items):
            cur.execute(f"INSERT INTO {table_name} (valor, columna, orden) VALUES (%s, %s, %s)", 
                       (item, 'pendiente', i))
        
        conn.commit()
        
    except Exception as e:
        conn.rollback()
        print(f"Error al generar {item_type}: {e}")
    finally:
        cur.close()
        conn.close()

def update_order(table_name, item_ids):
    """Función genérica para actualizar el orden de items"""
    if not item_ids:
        return []
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Preparar los datos para actualización masiva
        update_data = [(index, int(item_id)) for index, item_id in enumerate(item_ids)]
        
        # Actualizar todas las posiciones de una vez
        cur.executemany(f"UPDATE {table_name} SET orden=%s WHERE id=%s", update_data)
        conn.commit()
        
        # Obtener los items actualizados ordenados por posición
        cur_dict = conn.cursor(dictionary=True)
        cur_dict.execute(f"SELECT * FROM {table_name} WHERE columna='pendiente' ORDER BY orden ASC")
        items = cur_dict.fetchall()
        cur_dict.close()
        
    except Exception as e:
        conn.rollback()
        print(f"Error al actualizar orden en {table_name}: {e}")
        items = []
    finally:
        cur.close()
        conn.close()
    
    return items

def validate_order(table_name, item_type='numeros'):
    """Función genérica para validar el orden de items"""
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(f"SELECT valor FROM {table_name} WHERE columna='pendiente' ORDER BY orden ASC")
    data = cur.fetchall()
    cur.close()
    conn.close()

    if not data:
        return {"correcto": False, "mostrar": False, "mensaje": "", "orden": []}

    orden_actual = [d["valor"] for d in data]
    
    if item_type == 'numeros':
        orden_desc = sorted(orden_actual, reverse=True)  # Mayor a menor
        orden_asc = sorted(orden_actual)  # Menor a mayor
        
        es_desc = orden_actual == orden_desc
        es_asc = orden_actual == orden_asc
        
        if es_desc:
            mensaje = "¡Perfecto! Números ordenados de mayor a menor"
            correcto = True
            mostrar = True
        elif es_asc:
            mensaje = "¡Excelente! Números ordenados de menor a mayor"
            correcto = True
            mostrar = True
        else:
            mensaje = ""
            correcto = False
            mostrar = False
            
    elif item_type == 'letras':
        orden_alfabetico = sorted(orden_actual)  # Orden alfabético
        
        es_alfabetico = orden_actual == orden_alfabetico
        
        if es_alfabetico:
            mensaje = "¡Perfecto! Letras ordenadas alfabéticamente"
            correcto = True
            mostrar = True
        else:
            mensaje = ""
            correcto = False
            mostrar = False
    
    return {
        "correcto": correcto, 
        "mostrar": mostrar,
        "orden": orden_actual, 
        "mensaje": mensaje
    }

@app.route("/")
def index():
    # Obtener números
    numeros = get_items_from_table('items')
    if not numeros:
        generate_random_items('items', 'numeros', 10)
        numeros = get_items_from_table('items')
    
    # Obtener letras
    letras = get_items_from_table('letras')
    if not letras:
        generate_random_items('letras', 'letras', 5)
        letras = get_items_from_table('letras')

    return render_template("index.html", numeros=numeros, letras=letras)

@app.route("/ordenar", methods=["POST"])
def ordenar():
    """Endpoint para manejar el reordenamiento de números"""
    item_ids = request.form.getlist("item")
    
    if not item_ids:
        return render_template("components/columna.html", items=[], columna="pendiente", tipo="numeros")
    
    # Actualizar el orden usando función genérica
    items = update_order('items', item_ids)
    
    # Validar automáticamente el orden después del movimiento
    validacion = validate_order('items', 'numeros')
    
    return render_template("components/columna_con_validacion.html", 
                         items=items, 
                         columna="pendiente",
                         validacion=validacion,
                         tipo="numeros")

@app.route("/ordenar-letras", methods=["POST"])
def ordenar_letras():
    """Endpoint para manejar el reordenamiento de letras"""
    item_ids = request.form.getlist("item")
    
    if not item_ids:
        return render_template("components/columna.html", items=[], columna="pendiente", tipo="letras")
    
    # Actualizar el orden usando función genérica
    items = update_order('letras', item_ids)
    
    # Validar automáticamente el orden después del movimiento
    validacion = validate_order('letras', 'letras')
    
    return render_template("components/columna_con_validacion.html", 
                         items=items, 
                         columna="pendiente",
                         validacion=validacion,
                         tipo="letras")

@app.route("/nuevos-numeros")
def nuevos_numeros():
    """Generar nuevos números aleatorios"""
    generate_random_items('items', 'numeros', 10)
    items = get_items_from_table('items')
    return render_template("components/contenedor_numeros.html", items=items, columna="pendiente", tipo="numeros")

@app.route("/nuevas-letras")
def nuevas_letras():
    """Generar nuevas letras aleatorias"""
    generate_random_items('letras', 'letras', 5)
    items = get_items_from_table('letras')
    return render_template("components/contenedor_letras.html", items=items, columna="pendiente", tipo="letras")

# Para poder acceder a la app desde cualquier dispositivo en la red
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)
