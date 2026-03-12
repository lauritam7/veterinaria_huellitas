from flask import Flask, request, jsonify
import mysql.connector 
from mysql.connector import Error 

app = Flask(__name__)

# Configuración de la base de datos 
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '',
    'database': 'veterinaria_huellitas',
    'port': 3307
}

class Mascota: 
    ESPECIES_VALIDAS = ['perro', 'gato', 'ave', 'otro'] 
    
    def __init__(self, nombre, especie, edad, peso, id_dueno, id=None): 
        self.id = id 
        self.nombre = nombre 
        self.especie = especie.lower() 
        self.edad = edad 
        self.peso = peso 
        self.id_dueno = id_dueno
    
    def validar(self): 
        if self.especie not in self.ESPECIES_VALIDAS: 
            return False, f"Especie inválida. Use: {', '.join(self.ESPECIES_VALIDAS)}"
        
        # Corrección de rangos según BD
        if self.edad < 0 or self.edad > 30:   
            return False, "Edad debe estar entre 0 y 30 años" 
        
        if self.peso <= 0 or self.peso > 200: 
            return False, "Peso debe estar entre 0 y 200 kg" 
        
        if not self.nombre or len(self.nombre.strip()) == 0: 
            return False, "El nombre no puede estar vacío" 
        
        return True, "OK" 
    
    def guardar(self): 
        es_valido, mensaje = self.validar() 
        if not es_valido: 
            return False, mensaje 
        
        try: 
            conexion = mysql.connector.connect(**DB_CONFIG) 
            cursor = conexion.cursor() 
            query = "INSERT INTO mascotas (nombre, especie, edad, peso, id_dueno) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(query, (self.nombre, self.especie, self.edad, self.peso, self.id_dueno)) 
            conexion.commit() 
            self.id = cursor.lastrowid 
            cursor.close() 
            conexion.close() 
            return True, f"Mascota registrada con ID: {self.id}" 
        except Error as e: 
            return False, str(e)

    @staticmethod 
    def listar_todas(): 
        try: 
            conexion = mysql.connector.connect(**DB_CONFIG) 
            cursor = conexion.cursor(dictionary=True) 
            query = """
            SELECT m.id, m.nombre, m.especie, m.edad, m.peso,
            d.nombre AS dueno_nombre, d.apellido AS dueno_apellido
            FROM mascotas m
            JOIN duenos d ON m.id_dueno = d.id
            """
            cursor.execute(query) 
            resultados = cursor.fetchall() 
            cursor.close() 
            conexion.close() 
            return resultados 
        except Error as e: 
            return [] 

    @staticmethod 
    def eliminar(id_mascota): 
        try:
            conexion = mysql.connector.connect(**DB_CONFIG)
            cursor = conexion.cursor()
            query = "DELETE FROM mascotas WHERE id = %s"
            cursor.execute(query, (id_mascota,))
            conexion.commit()
            eliminado = cursor.rowcount > 0
            cursor.close()
            conexion.close()
            return eliminado
        except Error as e:
            return False

@app.route("/mascotas", methods=["GET"]) 
def obtener_mascotas(): 
    return jsonify(Mascota.listar_todas()), 200 

@app.route("/mascotas", methods=["POST"])
def crear_mascota(): 
    datos = request.json 
    # Aquí estaba el error: buscamos con 'ñ' primero porque así viene del HTML
    id_val = datos.get('id_dueño') or datos.get('id_dueno')
    
    if id_val is None:
        return jsonify({"error": "Falta el ID del dueño"}), 400

    mascota = Mascota( 
        nombre=datos.get('nombre'), 
        especie=datos.get('especie'), 
        edad=int(datos.get('edad')), 
        peso=float(datos.get('peso')), 
        id_dueno=int(id_val)
    ) 
    exito, mensaje = mascota.guardar() 
    return jsonify({"mensaje": mensaje}) if exito else jsonify({"error": mensaje}), 201 if exito else 400

@app.route("/duenos", methods=["GET"]) 
def obtener_dueños(): 
    try: 
        conexion = mysql.connector.connect(**DB_CONFIG) 
        cursor = conexion.cursor(dictionary=True) 
        cursor.execute("SELECT id, nombre, apellido FROM duenos ORDER BY apellido") 
        dueños = cursor.fetchall() 
        cursor.close() 
        conexion.close() 
        return jsonify(dueños), 200
    except Error as e: 
        return jsonify({"error": str(e)}), 500

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response 

if __name__ == '__main__':
    app.run(debug=True)