import os

import mysql.connector
from dotenv import load_dotenv
from mysql.connector import Error

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "academico"),
    "charset": "utf8mb4",
    "collation": "utf8mb4_unicode_ci",
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)



def listar_estudiantes():
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT e.id, e.nombre, e.apellido, e.correo, e.carrera_id,
                   c.nombre AS carrera
            FROM estudiantes e
            JOIN carreras c ON c.id = e.carrera_id
            ORDER BY e.apellido, e.nombre
            """
        )
        rows = cur.fetchall()
        conn.commit()
        return rows
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def obtener_estudiante(estudiante_id):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT e.id, e.nombre, e.apellido, e.correo, e.carrera_id,
                   c.nombre AS carrera
            FROM estudiantes e
            JOIN carreras c ON c.id = e.carrera_id
            WHERE e.id = %s
            """,
            (estudiante_id,),
        )
        row = cur.fetchone()
        conn.commit()
        return row
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def correo_estudiante_existe(correo, excluir_id=None):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        if excluir_id is None:
            cur.execute(
                "SELECT 1 FROM estudiantes WHERE correo = %s LIMIT 1",
                (correo,),
            )
        else:
            cur.execute(
                "SELECT 1 FROM estudiantes WHERE correo = %s AND id <> %s LIMIT 1",
                (correo, excluir_id),
            )
        row = cur.fetchone()
        conn.commit()
        return row is not None
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def crear_estudiante(nombre, apellido, correo, carrera_id):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO estudiantes (nombre, apellido, correo, carrera_id)
            VALUES (%s, %s, %s, %s)
            """,
            (nombre, apellido, correo, carrera_id),
        )
        nuevo_id = cur.lastrowid
        conn.commit()
        return nuevo_id
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def editar_estudiante(estudiante_id, nombre, apellido, correo, carrera_id):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE estudiantes
            SET nombre = %s, apellido = %s, correo = %s, carrera_id = %s
            WHERE id = %s
            """,
            (nombre, apellido, correo, carrera_id, estudiante_id),
        )
        afectadas = cur.rowcount
        conn.commit()
        return afectadas
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def eliminar_estudiante(estudiante_id):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM estudiantes WHERE id = %s", (estudiante_id,))
        afectadas = cur.rowcount
        conn.commit()
        return afectadas
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def existe_carrera(carrera_id):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM carreras WHERE id = %s LIMIT 1", (carrera_id,))
        row = cur.fetchone()
        conn.commit()
        return row is not None
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def obtener_carrera(carrera_id):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT id, nombre, descripcion FROM carreras WHERE id = %s",
            (carrera_id,),
        )
        row = cur.fetchone()
        conn.commit()
        return row
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def obtener_usuario(username):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT id, username, password_hash, rol
            FROM usuarios
            WHERE username = %s
            """,
            (username,),
        )
        row = cur.fetchone()
        conn.commit()
        return row
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def usuario_existe(username):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM usuarios WHERE username = %s LIMIT 1", (username,))
        row = cur.fetchone()
        conn.commit()
        return row is not None
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def listar_usuarios():
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id, username, rol FROM usuarios ORDER BY id")
        rows = cur.fetchall()
        conn.commit()
        return rows
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def crear_usuario(username, password_hash, rol):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO usuarios (username, password_hash, rol)
            VALUES (%s, %s, %s)
            """,
            (username, password_hash, rol),
        )
        nuevo_id = cur.lastrowid
        conn.commit()
        return nuevo_id
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()
