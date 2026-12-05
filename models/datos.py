# models/datos.py
# Modelo de datos: tablas y consultas de SQLite.
# Es el único archivo del proyecto que usa sqlite3.

import os
import csv
import sqlite3
import tempfile

# Ruta de la base de datos.
# En Vercel la carpeta del proyecto es de solo lectura: la base va a la carpeta temporal.
# En otros casos (local, PythonAnywhere) va en la carpeta raíz del proyecto.
if "VERCEL" in os.environ:
    RUTA_DB = os.path.join(tempfile.gettempdir(), "datos.db")
else:
    RUTA_DB = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "datos.db",
    )


def _conectar():
    conn = sqlite3.connect(RUTA_DB)
    conn.row_factory = sqlite3.Row
    return conn


def crear_tablas():
    """Crea las tablas movimientos y configuracion_mes si no existen."""
    conn = _conectar()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS movimientos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT NOT NULL,           -- YYYY-MM-DD
                descripcion TEXT NOT NULL,
                valor INTEGER NOT NULL,        -- COP, siempre positivo
                categoria TEXT NOT NULL,
                tipo TEXT NOT NULL,            -- ingreso / gasto
                estado_clasificacion TEXT NOT NULL  -- clasificado / por_clasificar
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS configuracion_mes (
                mes INTEGER NOT NULL,
                año INTEGER NOT NULL,
                ingreso_neto INTEGER NOT NULL,  -- COP
                PRIMARY KEY (mes, año)
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def guardar_movimiento(fecha, descripcion, valor, categoria, tipo, estado_clasificacion):
    """Inserta un movimiento y devuelve su id."""
    conn = _conectar()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO movimientos (fecha, descripcion, valor, categoria, tipo, estado_clasificacion)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (fecha, descripcion, valor, categoria, tipo, estado_clasificacion),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def listar_movimientos(mes, año):
    """Devuelve todos los movimientos de un mes, ordenados por fecha."""
    mes_texto = f"{mes:02d}"
    año_texto = str(año)
    conn = _conectar()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT id, fecha, descripcion, valor, categoria, tipo, estado_clasificacion
            FROM movimientos
            WHERE strftime('%m', fecha) = ? AND strftime('%Y', fecha) = ?
            ORDER BY fecha, id
            """,
            (mes_texto, año_texto),
        )
        filas = cur.fetchall()
        return [dict(f) for f in filas]
    finally:
        conn.close()


def listar_por_clasificar():
    """Devuelve los movimientos con estado_clasificacion = 'por_clasificar'."""
    conn = _conectar()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT id, fecha, descripcion, valor, categoria, tipo, estado_clasificacion
            FROM movimientos
            WHERE estado_clasificacion = 'por_clasificar'
            ORDER BY fecha, id
            """
        )
        filas = cur.fetchall()
        return [dict(f) for f in filas]
    finally:
        conn.close()


def clasificar_movimiento(id, categoria):
    """Actualiza la categoría de un movimiento y lo marca como clasificado."""
    conn = _conectar()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE movimientos
            SET categoria = ?, estado_clasificacion = 'clasificado'
            WHERE id = ?
            """,
            (categoria, id),
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


def guardar_ingreso_neto(mes, año, ingreso_neto):
    """Guarda o actualiza el ingreso neto de un mes."""
    conn = _conectar()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO configuracion_mes (mes, año, ingreso_neto)
            VALUES (?, ?, ?)
            ON CONFLICT(mes, año) DO UPDATE SET ingreso_neto = excluded.ingreso_neto
            """,
            (mes, año, ingreso_neto),
        )
        conn.commit()
    finally:
        conn.close()


def obtener_ingreso_neto(mes, año):
    """Devuelve el ingreso neto de un mes, o None si no está definido."""
    conn = _conectar()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT ingreso_neto FROM configuracion_mes
            WHERE mes = ? AND año = ?
            """,
            (mes, año),
        )
        fila = cur.fetchone()
        return fila["ingreso_neto"] if fila else None
    finally:
        conn.close()


def listar_totales_por_categoria(mes, año):
    """Suma el valor de los gastos clasificados del mes, agrupado por categoría.

    Solo cuenta tipo='gasto' y estado_clasificacion='clasificado'.
    Devuelve un diccionario, por ejemplo {"esenciales": 1500000, "disfrute": 300000}.
    Si no hay gastos clasificados en el mes, devuelve un diccionario vacío.
    """
    mes_texto = f"{mes:02d}"
    año_texto = str(año)
    conn = _conectar()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT categoria, SUM(valor) AS total
            FROM movimientos
            WHERE tipo = 'gasto'
              AND estado_clasificacion = 'clasificado'
              AND strftime('%m', fecha) = ?
              AND strftime('%Y', fecha) = ?
            GROUP BY categoria
            """,
            (mes_texto, año_texto),
        )
        filas = cur.fetchall()
        return {f["categoria"]: f["total"] for f in filas}
    finally:
        conn.close()


def listar_totales_ingresos(mes, año):
    """Suma el valor de los movimientos de tipo 'ingreso' del mes.

    Solo informativo: la base de la regla 50/30/20 es configuracion_mes.ingreso_neto.
    Devuelve un entero (0 si no hay ingresos en el mes).
    """
    mes_texto = f"{mes:02d}"
    año_texto = str(año)
    conn = _conectar()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT COALESCE(SUM(valor), 0) AS total
            FROM movimientos
            WHERE tipo = 'ingreso'
              AND strftime('%m', fecha) = ?
              AND strftime('%Y', fecha) = ?
            """,
            (mes_texto, año_texto),
        )
        fila = cur.fetchone()
        return fila["total"]
    finally:
        conn.close()


def importar_csv(ruta_archivo):
    """Importa un CSV del banco (separador ';') y lo guarda como 'por clasificar'.

    Columnas esperadas: fecha, descripcion, valor, saldo.
    Los gastos vienen en negativo y se guardan como valor positivo con tipo='gasto'.
    Los ingresos (valor positivo en el CSV) se guardan con tipo='ingreso'.
    """
    importados = 0
    with open(ruta_archivo, newline="", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo, delimiter=";")
        conn = _conectar()
        try:
            cur = conn.cursor()
            for fila in lector:
                fecha = fila["fecha"].strip()
                descripcion = fila["descripcion"].strip()
                valor_csv = int(fila["valor"])
                if valor_csv < 0:
                    valor = -valor_csv
                    tipo = "gasto"
                else:
                    valor = valor_csv
                    tipo = "ingreso"
                cur.execute(
                    """
                    INSERT INTO movimientos (fecha, descripcion, valor, categoria, tipo, estado_clasificacion)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (fecha, descripcion, valor, "por_clasificar", tipo, "por_clasificar"),
                )
                importados += 1
            conn.commit()
        finally:
            conn.close()
    return importados
