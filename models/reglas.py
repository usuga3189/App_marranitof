# models/reglas.py
# Reglas y validaciones del negocio.
# Aca van los calculos y validaciones; nada de SQL.

import re
from datetime import date

# Categorias permitidas para un movimiento (según PLAN.md / SPEC.md).
# "por_clasificar" se usa solo para los movimientos importados del CSV.
CATEGORIAS_MOVIMIENTO = [
    ("esenciales", "Esenciales"),
    ("disfrute", "Disfrute"),
    ("ahorro", "Ahorro"),
    ("colchon", "Colchon / fondo de emergencia"),
    ("renta_fija", "Renta fija (CDT)"),
    ("renta_variable", "Renta variable"),
    ("imprevistos", "Imprevistos"),
]
CATEGORIAS_VALIDAS = [c[0] for c in CATEGORIAS_MOVIMIENTO] + ["por_clasificar"]

TIPOS_MOVIMIENTO = [
    ("ingreso", "Ingreso"),
    ("gasto", "Gasto"),
]
TIPOS_VALIDOS = [t[0] for t in TIPOS_MOVIMIENTO]


def categoria_valida(categoria):
    """Devuelve True si la categoria pertenece al catalogo valido."""
    return categoria in CATEGORIAS_VALIDAS


def tipo_valido(tipo):
    """Devuelve True si el tipo es ingreso o gasto."""
    return tipo in TIPOS_VALIDOS


def validar_movimiento(fecha, descripcion, valor, categoria, tipo):
    """Valida los datos de un movimiento antes de guardarlo.

    Reglas (CA 1.2 y NEGOCIO.md regla 6 y 8):
    - Campos obligatorios no vacios: fecha, descripcion, valor, categoria.
    - Fecha no futura.
    - Valor no negativo (y debe ser numerico).
    - Categoria y tipo pertenecen al catalogo valido.

    Devuelve (es_valido, errores, datos_limpios).
    datos_limpios es un diccionario con fecha, descripcion, valor (int),
    categoria y tipo listos para guardar. Solo es confiable si es_valido es True.
    """
    errores = []

    fecha_limpia = (fecha or "").strip()
    descripcion_limpia = (descripcion or "").strip()
    valor_limpio = (valor or "").strip()
    categoria_limpia = (categoria or "").strip()
    tipo_limpio = (tipo or "").strip()

    # Campos obligatorios
    if not fecha_limpia:
        errores.append("La fecha es obligatoria.")
    if not descripcion_limpia:
        errores.append("La descripcion es obligatoria.")
    if not valor_limpio:
        errores.append("El valor es obligatorio.")
    if not categoria_limpia:
        errores.append("La categoria es obligatoria.")

    # Fecha: formato valido y no futura
    fecha_date = None
    if fecha_limpia:
        try:
            fecha_date = date.fromisoformat(fecha_limpia)
        except ValueError:
            errores.append("La fecha no tiene un formato valido (YYYY-MM-DD).")
        if fecha_date is not None and fecha_date > date.today():
            errores.append("La fecha no puede ser futura.")

    # Valor: numerico y no negativo
    valor_num = None
    if valor_limpio:
        try:
            valor_num = int(valor_limpio)
        except ValueError:
            errores.append("El valor debe ser un numero entero.")
        if valor_num is not None and valor_num < 0:
            errores.append("El valor no puede ser negativo.")

    # Categoria
    if categoria_limpia and not categoria_valida(categoria_limpia):
        errores.append("La categoria no es valida.")

    # Tipo
    if tipo_limpio and not tipo_valido(tipo_limpio):
        errores.append("El tipo no es valido.")

    es_valido = len(errores) == 0

    datos_limpios = {
        "fecha": fecha_limpia,
        "descripcion": descripcion_limpia,
        "valor": valor_num,
        "categoria": categoria_limpia,
        "tipo": tipo_limpio,
    }

    return es_valido, errores, datos_limpios


# ---------------------------------------------------------------------------
# Historia 2: resumen del mes con regla 50/30/20 (CA 2.1, 2.2, 2.3)
# ---------------------------------------------------------------------------

# Límites de la regla 50/30/20 (NEGOCIO.md, regla 2, 3 y 4).
LIMITE_ESENCIALES = 50  # % máximo del ingreso neto
LIMITE_DISFRUTE = 30    # % máximo del ingreso neto
MINIMO_AHORRO = 20      # % mínimo del ingreso neto

SEMAFORO_VERDE = "verde"
SEMAFORO_ROJO = "rojo"
SEMAFORO_GRIS = "gris"


def validar_ingreso_neto(texto):
    """Valida el ingreso neto del mes que escribe el usuario (CA 2.1).

    Reglas: no vacío, número entero (sin puntos ni decimales) y mayor o igual a 0.
    Devuelve (es_valido, mensaje_error, valor). Si es válido, mensaje_error es
    None y valor es un entero; si no, valor es None.
    """
    limpio = (texto or "").strip()
    if not limpio:
        return False, "El ingreso neto es obligatorio.", None
    if not re.fullmatch(r"-?[0-9]+", limpio):
        return False, "El ingreso neto debe ser un número entero, sin puntos ni decimales.", None
    valor = int(limpio)
    if valor < 0:
        return False, "El ingreso neto no puede ser negativo.", None
    return True, None, valor


def formatear_cop(valor):
    """Devuelve el monto en pesos con punto de miles, por ejemplo $1.800.000."""
    if valor is None:
        return None
    return "$" + f"{int(valor):,}".replace(",", ".")


def formatear_porcentaje(valor):
    """Devuelve el porcentaje con coma decimal, por ejemplo 47,2 %."""
    if valor is None:
        return None
    return f"{valor:.1f}".replace(".", ",") + " %"


def porcentaje_de(monto, ingreso_neto):
    """Porcentaje de un monto frente al ingreso neto (0 a 100 y más)."""
    return monto / ingreso_neto * 100


def ahorro_e_inversion(ingreso_neto, esenciales, disfrute, imprevistos):
    """Ahorro e inversión del mes (NEGOCIO.md, sección 4).

    ahorro = ingreso neto - esenciales - disfrute - imprevistos.
    Los imprevistos reducen el ahorro (SPEC.md, CA 3.3).
    """
    return ingreso_neto - esenciales - disfrute - imprevistos


def semaforo_esenciales(porcentaje):
    """Verde si esenciales <= 50 %; rojo si lo supera (CA 2.2)."""
    return SEMAFORO_VERDE if porcentaje <= LIMITE_ESENCIALES else SEMAFORO_ROJO


def semaforo_disfrute(porcentaje):
    """Verde si disfrute <= 30 %; rojo si lo supera (CA 2.3)."""
    return SEMAFORO_VERDE if porcentaje <= LIMITE_DISFRUTE else SEMAFORO_ROJO


def semaforo_ahorro(porcentaje):
    """Verde si ahorro e inversión >= 20 %; rojo si es menor (CA 2.3)."""
    return SEMAFORO_VERDE if porcentaje >= MINIMO_AHORRO else SEMAFORO_ROJO


def calcular_resumen_mes(ingreso_neto, totales_por_categoria):
    """Calcula los indicadores 50/30/20 del mes.

    Parámetros:
    - ingreso_neto: entero en COP, o None si el usuario aún no lo ha ingresado.
    - totales_por_categoria: diccionario {categoria: suma} de los gastos
      clasificados del mes (salida de datos.listar_totales_por_categoria).

    Reglas de estado:
    - Sin ingreso neto (None o 0): no se inventa un valor; porcentajes y
      semáforos quedan sin datos (gris). Sí se muestran los montos registrados.
    - Con ingreso neto y sin movimientos (no hay gastos clasificados en el mes):
      esenciales y disfrute en 0 % (verde) y ahorro e inversión en 100 % (verde).

    Devuelve un diccionario con:
    - ingreso_neto, ingreso_neto_texto
    - sin_ingreso (bool), sin_movimientos (bool)
    - indicadores: lista de 3 diccionarios (esenciales, disfrute, ahorro), cada
      uno con clave, nombre, limite_texto, monto, monto_texto, porcentaje,
      porcentaje_texto, semaforo ("verde", "rojo" o "gris") y estado_texto.
    """
    totales = totales_por_categoria or {}
    sin_movimientos = not totales
    sin_ingreso = ingreso_neto is None or ingreso_neto <= 0

    # Sin gastos clasificados, cada categoría vale 0. Con ingreso cargado,
    # eso da 0 % en esenciales y disfrute, y 100 % de ahorro (verde).
    esenciales = int(totales.get("esenciales", 0))
    disfrute = int(totales.get("disfrute", 0))
    imprevistos = int(totales.get("imprevistos", 0))

    # El ahorro necesita ingreso neto para existir.
    if sin_ingreso:
        ahorro = None
    else:
        ahorro = ahorro_e_inversion(ingreso_neto, esenciales, disfrute, imprevistos)

    # Texto de estado cuando no hay ingreso neto.
    estado_sin_ingreso = "Sin datos" if sin_movimientos else "Sin ingreso neto"

    indicadores = []

    # --- Esenciales ---
    if sin_ingreso:
        pct_esenciales = None
        semaforo = SEMAFORO_GRIS
        estado = estado_sin_ingreso
    else:
        pct_esenciales = porcentaje_de(esenciales, ingreso_neto)
        semaforo = semaforo_esenciales(pct_esenciales)
        estado = "Dentro del límite" if semaforo == SEMAFORO_VERDE else "Supera el límite"
    indicadores.append(_indicador(
        "esenciales", "Esenciales", "Hasta 50 %",
        esenciales, pct_esenciales, semaforo, estado,
    ))

    # --- Disfrute ---
    if sin_ingreso:
        pct_disfrute = None
        semaforo = SEMAFORO_GRIS
        estado = estado_sin_ingreso
    else:
        pct_disfrute = porcentaje_de(disfrute, ingreso_neto)
        semaforo = semaforo_disfrute(pct_disfrute)
        estado = "Dentro del límite" if semaforo == SEMAFORO_VERDE else "Supera el límite"
    indicadores.append(_indicador(
        "disfrute", "Disfrute", "Hasta 30 %",
        disfrute, pct_disfrute, semaforo, estado,
    ))

    # --- Ahorro e inversión ---
    if sin_ingreso:
        pct_ahorro = None
        semaforo = SEMAFORO_GRIS
        estado = estado_sin_ingreso
    else:
        pct_ahorro = porcentaje_de(ahorro, ingreso_neto)
        semaforo = semaforo_ahorro(pct_ahorro)
        estado = "Cumple el mínimo" if semaforo == SEMAFORO_VERDE else "Por debajo del mínimo"
    indicadores.append(_indicador(
        "ahorro", "Ahorro e inversión", "Al menos 20 %",
        ahorro, pct_ahorro, semaforo, estado,
    ))

    return {
        "ingreso_neto": None if sin_ingreso else ingreso_neto,
        "ingreso_neto_texto": None if sin_ingreso else formatear_cop(ingreso_neto),
        "sin_ingreso": sin_ingreso,
        "sin_movimientos": sin_movimientos,
        "indicadores": indicadores,
    }


def _indicador(clave, nombre, limite_texto, monto, porcentaje, semaforo, estado_texto):
    """Arma el diccionario de un indicador con sus textos ya formateados."""
    return {
        "clave": clave,
        "nombre": nombre,
        "limite_texto": limite_texto,
        "monto": monto,
        "monto_texto": formatear_cop(monto) if monto is not None else None,
        "porcentaje": round(porcentaje, 1) if porcentaje is not None else None,
        "porcentaje_texto": formatear_porcentaje(porcentaje) if porcentaje is not None else None,
        "semaforo": semaforo,
        "estado_texto": estado_texto,
    }
