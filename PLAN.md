# PLAN.md

Plan de construcción de la app de finanzas personales.
Fuente: SPEC.md, NEGOCIO.md, AGENTS.md y respuestas del equipo humano.

## 1. Archivos

- app.py: crea la app de Flask en la variable `app` y registra los controladores. Punto de entrada (`python app.py`).
- controllers/movimientos.py: rutas de /movimientos (formulario, guardar movimiento, lista, importar CSV).
- controllers/resumen.py: ruta de / (resumen del mes con regla 50/30/20, semáforos y colchón).
- models/datos.py: tablas y consultas de SQLite. Solo archivo que usa sqlite3. Crea datos.db al arrancar si no existe.
- models/reglas.py: cálculos y validaciones del negocio (porcentajes, semáforos, colchón, validación de movimiento).
- templates/base.html: plantilla base del kit de diseño. No se reescribe.
- templates/movimientos.html: página /movimientos con formulario, importador CSV y lista de movimientos.
- templates/resumen.html: página / con ingreso neto, porcentajes, semáforos y estado del colchón.
- static/estilos.css: apariencia del kit de diseño. No se reescribe.
- requirements.txt: solo flask.

## 2. Datos

movimientos (tabla):
- id: identificador entero.
- fecha: texto (YYYY-MM-DD).
- descripcion: texto.
- valor: entero (COP, siempre positivo).
- categoria: texto (esenciales, disfrute, ahorro, colchón, renta fija, renta variable, imprevistos).
- tipo: texto (ingreso / gasto).
- estado_clasificacion: texto (clasificado / por_clasificar).
Ejemplo: {id: 1, fecha: "2026-12-03", descripcion: "Arriendo apartamento", valor: 1100000, categoria: "esenciales", tipo: "gasto", estado_clasificacion: "clasificado"}

configuracion_mes (tabla):
- mes: entero (1-12).
- año: entero.
- ingreso_neto: entero (COP).
Clave primaria compuesta: (mes, año).
Ejemplo: {mes: 12, año: 2026, ingreso_neto: 1800000}

## 3. Tareas

Historia 1 — Registrar e importar movimientos (debe poder construirse y probarse sola):
- [x] T1 (datos) models/datos.py: crea tablas movimientos y configuracion_mes; guarda y lista movimientos. Ayuda a cumplir CA 1.1.
  - Corrección para Vercel: RUTA_DB usa la carpeta temporal cuando existe VERCEL. Local y PythonAnywhere no cambian.
- [x] T2 (datos) models/datos.py: importa CSV con separador punto y coma y marca los movimientos como "por clasificar". Ayuda a cumplir CA 1.3.
- [x] T3 (backend) models/reglas.py: valida movimiento (campos no vacíos, fecha no futura, monto no negativo). Ayuda a cumplir CA 1.2.
- [x] T4 (backend) app.py, controllers/movimientos.py: crea app Flask, registra rutas GET/POST /movimientos (formulario, guardar, lista) e importar CSV. Ayuda a cumplir CA 1.1, 1.2, 1.3.
  - Corrección CA 1.1 aplicada: GET /movimientos acepta ?mes= y ?anio=; tras guardar, redirige al mes de la fecha guardada. Solo controllers/movimientos.py.
- [x] T5 (frontend) templates/movimientos.html: formulario, importador CSV y lista de movimientos. Ayuda a cumplir CA 1.1, 1.2, 1.3.

Historia 2 — Resumen del mes con regla 50/30/20:
- [x] T6 (datos) models/datos.py: guarda y lee ingreso_neto de configuracion_mes; consulta movimientos por categoría del mes. Ayuda a cumplir CA 2.1.
- [x] T7 (backend) models/reglas.py: calcula porcentajes de esenciales, disfrute y ahorro; define semáforos rojo/verde. Ayuda a cumplir CA 2.1, 2.2, 2.3.
  - Corrección para despliegue: con ingreso neto > 0 y sin gastos, semáforos en verde (0 %, 0 %, 100 %). Sin ingreso neto siguen grises. Función nueva validar_ingreso_neto (CA 2.1).
- [x] T8 (backend) controllers/resumen.py: ruta GET / con ingreso neto y cálculos del mes. Ayuda a cumplir CA 2.1.
  - Corrección para despliegue: nueva ruta POST /ingreso-neto (resumen.guardar_ingreso_neto). Pasa error_ingreso a resumen.html.
- [x] T9 (frontend) templates/resumen.html: muestra ingreso neto, porcentajes y semáforos. Ayuda a cumplir CA 2.1, 2.2, 2.3.
  - Corrección para despliegue (frontend, hecha): resumen.html tiene el formulario POST /ingreso-neto con el campo ingreso_neto, el botón Guardar ingreso neto, el mensaje error_ingreso y el enlace Registrar movimientos. Verificado con base temporal. Además se creó templates/clasificar.html (defecto 1 de QA/historia 1) y se agregó el enlace Ir al resumen en movimientos.html.

Historia 3 — Colchón de emergencia:
- [ ] T10 (datos) models/datos.py: consulta movimientos de categoría colchón e imprevistos. Ayuda a cumplir CA 3.1.
- [ ] T11 (backend) models/reglas.py: calcula total del colchón, meses de esenciales cubiertos, aviso si menos de 3 meses; imprevisto reduce el ahorro. Ayuda a cumplir CA 3.1, 3.2, 3.3.
- [ ] T12 (frontend) templates/resumen.html: muestra colchón, meses cubiertos y aviso. Ayuda a cumplir CA 3.1, 3.2.

## 4. Decisiones

1. El ingreso neto se ingresa a mano por el usuario (respuesta 2): en la versión 1 no hay conexión automática con bancos, por lo tanto no se calcula sumando movimientos de tipo ingreso.
2. Los gastos del CSV se guardan en positivo (respuesta 3): el valor viene en negativo en el extracto, pero el modelo lo normaliza al guardar; el tipo (ingreso/gasto) define el sentido del movimiento.
3. El colchón se alimenta de movimientos categorizados como "colchón" (respuesta 4): no es un monto aparte, así se reusa la tabla de movimientos y queda trazable cada aporte.

Lista de tareas (pocas líneas):
T1 datos models/datos.py tablas y guardar/listar movimientos (CA 1.1).
T2 datos models/datos.py importar CSV "por clasificar" (CA 1.3).
T3 backend models/reglas.py validar movimiento (CA 1.2).
T4 backend app.py + controllers/movimientos.py rutas /movimientos e importar CSV (CA 1.1, 1.2, 1.3).
T5 frontend templates/movimientos.html formulario, importador y lista (CA 1.1, 1.2, 1.3).
T6 datos models/datos.py configuracion_mes y movimientos por categoría (CA 2.1).
T7 backend models/reglas.py porcentajes y semáforos (CA 2.1, 2.2, 2.3).
T8 backend controllers/resumen.py ruta / (CA 2.1).
T9 frontend templates/resumen.html ingreso neto, porcentajes y semáforos (CA 2.1, 2.2, 2.3).
T10 datos models/datos.py consultas colchón e imprevistos (CA 3.1).
T11 backend models/reglas.py colchón, meses cubiertos, aviso, imprevisto reduce ahorro (CA 3.1, 3.2, 3.3).
T12 frontend templates/resumen.html colchón, meses y aviso (CA 3.1, 3.2).
