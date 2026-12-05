"""Controlador del resumen del mes.

Rutas:
- GET  /              : resumen del mes actual con regla 50/30/20 y semáforos (plantilla resumen.html).
- POST /ingreso-neto  : guarda el ingreso neto del mes actual (campo "ingreso_neto").
                        Si no es válido, vuelve a mostrar resumen.html con error_ingreso.
"""
from datetime import date

from flask import Blueprint, redirect, render_template, request, url_for

from models import datos
from models import reglas

bp = Blueprint("resumen", __name__)

MESES_NOMBRES = {
    1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
    5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
    9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre",
}


def _pagina_resumen(error_ingreso=None):
    """Arma los datos de la página de inicio y devuelve resumen.html.

    La usan el GET de / y el POST de /ingreso-neto cuando hay error.
    """
    hoy = date.today()
    mes = hoy.month
    anio = hoy.year

    ingreso_neto = datos.obtener_ingreso_neto(mes, anio)
    totales = datos.listar_totales_por_categoria(mes, anio)
    resumen_mes = reglas.calcular_resumen_mes(ingreso_neto, totales)

    return render_template(
        "resumen.html",
        mes=mes,
        anio=anio,
        mes_nombre=MESES_NOMBRES[mes],
        resumen=resumen_mes,
        error_ingreso=error_ingreso,
    )


@bp.route("/", methods=["GET"])
def resumen():
    """Página de inicio: resumen del mes actual."""
    return _pagina_resumen()


@bp.route("/ingreso-neto", methods=["POST"])
def guardar_ingreso_neto():
    """Guarda el ingreso neto del mes actual. Si no es válido, no guarda."""
    hoy = date.today()
    es_valido, error, valor = reglas.validar_ingreso_neto(
        request.form.get("ingreso_neto", "")
    )
    if not es_valido:
        return _pagina_resumen(error_ingreso=error)

    datos.guardar_ingreso_neto(hoy.month, hoy.year, valor)
    return redirect(url_for("resumen.resumen"))
