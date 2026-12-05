"""Controlador de movimientos.

Rutas:
- GET    /movimientos[?mes=&anio=]       : formulario, importador y lista del mes pedido (por defecto, el actual).
- POST   /movimientos                    : guarda un movimiento nuevo (validado).
- POST   /movimientos/importar           : importa un CSV del banco.
- GET/POST /movimientos/clasificar/<id>  : clasifica un movimiento importado (opcional).
"""
import os
import tempfile

from flask import Blueprint, render_template, request, redirect, url_for

from models import datos
from models import reglas
from datetime import date

bp = Blueprint("movimientos", __name__)

MESES_NOMBRES = {
    1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
    5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
    9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre",
}


def _entero_o_none(texto, minimo, maximo):
    """Convierte un parametro de la URL a entero. Devuelve None si no es valido."""
    try:
        valor = int(texto)
    except (TypeError, ValueError):
        return None
    if valor < minimo or valor > maximo:
        return None
    return valor


@bp.route("/movimientos", methods=["GET", "POST"])
def movimientos():
    """Pagina de movimientos: formulario, importador CSV y lista del mes pedido (?mes=&anio=) o del mes actual."""
    hoy = date.today()
    mes = _entero_o_none(request.args.get("mes"), 1, 12)
    anio = _entero_o_none(request.args.get("anio"), 1, 9999)
    if mes is None:
        mes = hoy.month
    if anio is None:
        anio = hoy.year

    # Estado de la ultima importacion (viene por parametros de la redireccion).
    import_ok = request.args.get("import_ok")
    import_n = request.args.get("import_n")
    import_error = request.args.get("import_error")

    errores = None
    movimiento_form = None  # valores del formulario para rellenar si hubo error

    if request.method == "POST":
        fecha = request.form.get("fecha", "")
        descripcion = request.form.get("descripcion", "")
        valor = request.form.get("valor", "")
        categoria = request.form.get("categoria", "")
        tipo = request.form.get("tipo", "")

        es_valido, errores, datos_limpios = reglas.validar_movimiento(
            fecha, descripcion, valor, categoria, tipo
        )

        if not es_valido:
            # Volver a mostrar el formulario con los errores y lo ya escrito.
            movimiento_form = {
                "fecha": fecha,
                "descripcion": descripcion,
                "valor": valor,
                "categoria": categoria,
                "tipo": tipo,
            }
        else:
            # Movimiento manual: ya trae categoria, queda como clasificado.
            datos.guardar_movimiento(
                datos_limpios["fecha"],
                datos_limpios["descripcion"],
                datos_limpios["valor"],
                datos_limpios["categoria"],
                datos_limpios["tipo"],
                "clasificado",
            )
            # Volver al mes de la fecha guardada para que el movimiento se vea.
            fecha_guardada = date.fromisoformat(datos_limpios["fecha"])
            return redirect(
                url_for(
                    "movimientos.movimientos",
                    mes=fecha_guardada.month,
                    anio=fecha_guardada.year,
                )
            )

    movimientos_lista = datos.listar_movimientos(mes, anio)
    por_clasificar = datos.listar_por_clasificar()

    return render_template(
        "movimientos.html",
        mes=mes,
        anio=anio,
        mes_nombre=MESES_NOMBRES[mes],
        hoy=hoy.isoformat(),
        movimientos=movimientos_lista,
        por_clasificar=por_clasificar,
        categorias=reglas.CATEGORIAS_MOVIMIENTO,
        tipos=reglas.TIPOS_MOVIMIENTO,
        errores=errores,
        movimiento=movimiento_form,
        import_ok=import_ok,
        import_n=import_n,
        import_error=import_error,
    )


@bp.route("/movimientos/importar", methods=["POST"])
def importar_csv():
    """Importa un archivo CSV del banco (separador ';') y lo marca 'por clasificar'."""
    archivo = request.files.get("archivo")

    if not archivo or archivo.filename == "":
        return redirect(url_for("movimientos.movimientos") + "?import_error=1")

    fd, ruta = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    try:
        archivo.save(ruta)
        n = datos.importar_csv(ruta)
        return redirect(
            url_for("movimientos.movimientos") + f"?import_ok=1&import_n={n}"
        )
    except Exception:
        return redirect(url_for("movimientos.movimientos") + "?import_error=1")
    finally:
        try:
            os.unlink(ruta)
        except OSError:
            pass


@bp.route("/movimientos/clasificar/<int:id>", methods=["GET", "POST"])
def clasificar(id):
    """(Opcional) Formulario para clasificar un movimiento importado."""
    movimiento = None
    for m in datos.listar_por_clasificar():
        if m["id"] == id:
            movimiento = m
            break

    if movimiento is None:
        return redirect(url_for("movimientos.movimientos"))

    if request.method == "POST":
        categoria = request.form.get("categoria", "").strip()
        if not categoria or not reglas.categoria_valida(categoria):
            return render_template(
                "clasificar.html",
                movimiento=movimiento,
                categorias=reglas.CATEGORIAS_MOVIMIENTO,
                error="La categoria no es valida.",
            )
        datos.clasificar_movimiento(id, categoria)
        return redirect(url_for("movimientos.movimientos"))

    return render_template(
        "clasificar.html",
        movimiento=movimiento,
        categorias=reglas.CATEGORIAS_MOVIMIENTO,
    )
