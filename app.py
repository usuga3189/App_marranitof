"""Punto de entrada de la app de finanzas personales.

Crea la app de Flask en la variable `app`, crea las tablas al arrancar
y registra los controladores de rutas.
"""
import os

from flask import Flask

from models.datos import crear_tablas
from controllers.movimientos import bp as movimientos_bp
from controllers.resumen import bp as resumen_bp

app = Flask(__name__)
app.secret_key = "dev-cambiar-en-produccion"

# Crear tablas (movimientos y configuracion_mes) si no existen.
crear_tablas()

# Registrar controladores.
app.register_blueprint(movimientos_bp)
app.register_blueprint(resumen_bp)


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=puerto, debug=True)
