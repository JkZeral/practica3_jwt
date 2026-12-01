import os
import re
from datetime import timedelta

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager, create_access_token
from mysql.connector import IntegrityError
from werkzeug.security import check_password_hash

import db
from auth import rol_requerido

load_dotenv()
app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.getenv(
    "JWT_SECRET", "clave-de-desarrollo-cambiar-en-.env"
)
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=30)

jwt = JWTManager(app)

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
MAX_NOMBRE = 80
MAX_APELLIDO = 80
MAX_CORREO = 120


def _texto(valor):
    return valor.strip() if isinstance(valor, str) else ""


def validar_estudiante(datos):
    errores = {}

    nombre = _texto(datos.get("nombre"))
    apellido = _texto(datos.get("apellido"))
    correo = _texto(datos.get("correo")).lower()
    carrera_raw = datos.get("carrera_id")
    carrera_id = None

    if not nombre:
        errores["nombre"] = "El nombre es obligatorio."
    elif len(nombre) > MAX_NOMBRE:
        errores["nombre"] = f"El nombre admite como máximo {MAX_NOMBRE} caracteres."

    if not apellido:
        errores["apellido"] = "El apellido es obligatorio."
    elif len(apellido) > MAX_APELLIDO:
        errores["apellido"] = (
            f"El apellido admite como máximo {MAX_APELLIDO} caracteres."
        )

    if not correo:
        errores["correo"] = "El correo es obligatorio."
    elif len(correo) > MAX_CORREO:
        errores["correo"] = f"El correo admite como máximo {MAX_CORREO} caracteres."
    elif not EMAIL_RE.match(correo):
        errores["correo"] = "El correo no tiene un formato válido."

    if carrera_raw is None or carrera_raw == "":
        errores["carrera_id"] = "La carrera es obligatoria."
    else:
        try:
            carrera_id = int(carrera_raw)
        except (TypeError, ValueError):
            errores["carrera_id"] = "La carrera debe ser un número entero."
        else:
            if carrera_id <= 0:
                errores["carrera_id"] = "La carrera debe ser un id positivo."
            elif not db.existe_carrera(carrera_id):
                errores["carrera_id"] = "La carrera indicada no existe."

    limpio = {
        "nombre": nombre,
        "apellido": apellido,
        "correo": correo,
        "carrera_id": carrera_id,
    }
    return errores, limpio


def error_validacion(errores):
    return (
        jsonify(
            {
                "error": "Datos inválidos.",
                "detalles": errores,
            }
        ),
        400,
    )

@jwt.unauthorized_loader
def token_faltante(motivo):
    return (
        jsonify(
            {
                "error": "Token de acceso requerido.",
                "detalle": motivo,
            }
        ),
        401,
    )


@jwt.invalid_token_loader
def token_invalido(motivo):
    return (
        jsonify(
            {
                "error": "Token inválido.",
                "detalle": motivo,
            }
        ),
        401,
    )


@jwt.expired_token_loader
def token_expirado(jwt_header, jwt_payload):
    return (
        jsonify(
            {
                "error": "El token ha expirado. Inicia sesión de nuevo.",
            }
        ),
        401,
    )


@jwt.revoked_token_loader
def token_revocado(jwt_header, jwt_payload):
    return jsonify({"error": "El token fue revocado."}), 401


@app.errorhandler(404)
def ruta_no_encontrada(error):
    return jsonify({"error": "Ruta o recurso no encontrado."}), 404


@app.errorhandler(405)
def metodo_no_permitido(error):
    return jsonify({"error": "Método HTTP no permitido para esta ruta."}), 405


@app.get("/")
def inicio():
    return jsonify(
        {
            "mensaje": "API de estudiantes con JWT — Práctica 3",
            "endpoints": {
                "login": "POST /api/login",
                "listar": "GET /api/estudiantes (público)",
                "crear": "POST /api/estudiantes (editor, admin)",
                "editar": "PUT /api/estudiantes/<id> (editor, admin)",
                "eliminar": "DELETE /api/estudiantes/<id> (admin)",
            },
        }
    )


@app.post("/api/login")
def login():
    datos = request.get_json(silent=True) or request.form

    username = _texto(datos.get("username"))
    password = datos.get("password")

    if not username or not isinstance(password, str) or not password:
        return (
            jsonify({"error": "Usuario y contraseña son obligatorios."}),
            400,
        )

    usuario = db.obtener_usuario(username)
    if usuario is None or not check_password_hash(
        usuario["password_hash"], password
    ):
        return jsonify({"error": "Credenciales incorrectas."}), 401

    token = create_access_token(
        identity=usuario["username"],
        additional_claims={"rol": usuario["rol"]},
    )

    return (
        jsonify(
            {
                "access_token": token,
                "token_type": "Bearer",
                "expires_in": 1800,
                "username": usuario["username"],
                "rol": usuario["rol"],
            }
        ),
        200,
    )

@app.get("/api/estudiantes")
def listar_estudiantes():
    estudiantes = db.listar_estudiantes()
    return jsonify({"total": len(estudiantes), "estudiantes": estudiantes}), 200


@app.post("/api/estudiantes")
@rol_requerido("editor", "admin")
def crear_estudiante():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({"error": "El cuerpo debe ser un objeto JSON."}), 400

    errores, limpio = validar_estudiante(datos)
    if errores:
        return error_validacion(errores)

    if db.correo_estudiante_existe(limpio["correo"]):
        return jsonify({"error": "El correo ya está registrado."}), 409

    try:
        nuevo_id = db.crear_estudiante(
            limpio["nombre"],
            limpio["apellido"],
            limpio["correo"],
            limpio["carrera_id"],
        )
    except IntegrityError:
        return jsonify({"error": "El correo ya está registrado."}), 409
    estudiante = db.obtener_estudiante(nuevo_id)

    return (
        jsonify({"mensaje": "Estudiante creado.", "estudiante": estudiante}),
        201,
    )


@app.put("/api/estudiantes/<int:estudiante_id>")
@rol_requerido("editor", "admin")
def editar_estudiante(estudiante_id):
    if db.obtener_estudiante(estudiante_id) is None:
        return jsonify({"error": "Estudiante no encontrado."}), 404

    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({"error": "El cuerpo debe ser un objeto JSON."}), 400

    errores, limpio = validar_estudiante(datos)
    if errores:
        return error_validacion(errores)

    if db.correo_estudiante_existe(limpio["correo"], excluir_id=estudiante_id):
        return jsonify({"error": "El correo ya está registrado."}), 409

    try:
        db.editar_estudiante(
            estudiante_id,
            limpio["nombre"],
            limpio["apellido"],
            limpio["correo"],
            limpio["carrera_id"],
        )
    except IntegrityError:
        return jsonify({"error": "El correo ya está registrado."}), 409
    estudiante = db.obtener_estudiante(estudiante_id)

    return (
        jsonify(
            {"mensaje": "Estudiante actualizado.", "estudiante": estudiante}
        ),
        200,
    )


@app.delete("/api/estudiantes/<int:estudiante_id>")
@rol_requerido("admin")
def eliminar_estudiante(estudiante_id):
    if db.obtener_estudiante(estudiante_id) is None:
        return jsonify({"error": "Estudiante no encontrado."}), 404

    db.eliminar_estudiante(estudiante_id)
    return jsonify({"mensaje": "Estudiante eliminado."}), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
