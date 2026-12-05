# QA: Historia 1 (criterios 1.1, 1.2 y 1.3)

## Revisión 2 (tras la corrección del CA 1.1)

Revisión hecha leyendo el código. No se ejecutó la app ni se hicieron clics en el navegador. Los pasos de navegador son para que una persona los compruebe.

### Criterios

**1.1 CUMPLE**
- Evidencia: `controllers/movimientos.py` L64-95. Si la validación pasa, guarda con `datos.guardar_movimiento` y redirige a `movimientos.movimientos?mes=<mes de la fecha>&anio=<año de la fecha>` (L87-94). GET lee `mes` y `anio` (L42-47) y pide la lista del mes con `datos.listar_movimientos` (L97). `models/datos.py` L73-92 filtra por `strftime('%m')` y `strftime('%Y')`, así que la fila aparece. El corregido funciona para fechas de cualquier mes.
- Pasos:
  1. Ejecutar `python app.py` y abrir http://localhost:5000/movimientos.
  2. Escribir fecha 2026-11-10, descripción "Prueba noviembre", valor 50000, categoría Esenciales, tipo Gasto. Clic en "Guardar movimiento".
  3. Esperado: la URL cambia a `/movimientos?mes=11&anio=2026`. El título dice "Movimientos de Noviembre 2026" y la fila aparece en la lista con estado "clasificado".
  4. Repetir con fecha de hoy (2026-12-05). Esperado: vuelve a `mes=12&anio=2026` y la fila aparece.
- Observación: no hay enlaces para cambiar de mes. Para ver otro mes hay que escribir la URL a mano.

**1.2 CUMPLE**
- Evidencia: `models/reglas.py` L52-56 (espacios cuentan como vacíos), L59-66 (campos obligatorios), L68-76 (fecha futura), L78-86 (valor negativo). `controllers/movimientos.py` L68-76: si hay errores, no guarda y vuelve a mostrar el formulario con los errores. `templates/movimientos.html` L11-19 muestra la lista de errores.
- Pasos:
  1. Abrir /movimientos. Poner fecha 2027-01-01, descripción "Prueba", valor 1000, categoría y tipo válidos. Clic en "Guardar movimiento". Esperado: "La fecha no puede ser futura." La lista no cambia.
  2. Descripción "   " (solo espacios), resto válido. Esperado: "La descripcion es obligatoria."
  3. Dejar el valor vacío, o escribir -5000. El navegador bloquea el envío con su propio mensaje (`required` y `min="0"` en `templates/movimientos.html` L55-67). El mensaje de la app no aparece en estos dos casos. Se marca como observación.
  4. Tras cualquier error, la lista no gana filas.
- Observación: con valor vacío o negativo, el error lo muestra el navegador, no la app. La app también lo valida en el servidor (`reglas.py` L63-64 y L85-86), pero no se ve con un clic normal.

**1.3 CUMPLE** (con reservas)
- Evidencia: `templates/movimientos.html` L95-101 (formulario con `accept=".csv"`). `controllers/movimientos.py` L118-140 recibe el archivo y llama a `datos.importar_csv`. `models/datos.py` L177-178 usa separador `;`. L183-185 toma fecha, descripcion y valor (saldo se ignora). L186-191 convierte gastos negativos a tipo gasto con valor positivo. L197 guarda `estado_clasificacion = "por_clasificar"`. La sección "Por clasificar" está en `templates/movimientos.html` L139-173. Revisé los tres CSV de `Insumos/`: son UTF-8 sin BOM, con encabezado `fecha;descripcion;valor;saldo` y fechas ISO.
- Pasos:
  1. Abrir /movimientos y bajar a "Importar extracto bancario (CSV)".
  2. Elegir `extracto_banco_simulado_2026-12 (1).csv` y clic en "Importar CSV". Esperado: alerta verde "Importación exitosa: 22 movimiento(s)...".
  3. Esperado en la lista de diciembre: 22 filas con estado "por_clasificar". Los gastos aparecen como "gasto" con valor positivo, y "Pago de nomina" y "Prima de servicios" como "ingreso".
  4. Esperado en la sección "Por clasificar": las mismas filas.
  5. Importar el de 2026-10. Esperado: la alerta aparece, pero la página sigue en diciembre. Las filas de octubre solo se ven en "Por clasificar", no en la lista del mes.
  6. Subir un archivo que no sea CSV con `;`. Esperado: alerta roja "No se pudo importar el archivo...".
- Reservas: (a) las filas de otros meses no aparecen en la lista del mes, porque la redirección no lleva `mes` ni `anio` (`controllers/movimientos.py` L131-133). (b) Se guarda la categoría literal `"por_clasificar"` (`models/datos.py` L197). (c) Importar dos veces duplica filas.

### Reglas de AGENTS.md

- **Solo models/datos.py usa sqlite3:** CUMPLE. `import sqlite3` aparece solo en `models/datos.py` L7. Los SQL (`execute`, `INSERT`, `SELECT`, `UPDATE`) aparecen solo en ese archivo.
- **Controladores sin SQL:** CUMPLE. Ningún `.execute`, `SELECT`, `INSERT` ni `UPDATE` en `controllers/`.
- **Controladores sin cálculos del negocio:** CUMPLE CON OBSERVACIÓN. No hay aritmética de negocio. Pero `controllers/movimientos.py` L85 fija el estado "clasificado" para los movimientos manuales. Eso es una regla del negocio y debería estar en `reglas.py`. También L24-35 valida los rangos de `mes` y `anio`.
- **Plantillas sin cálculos:** CUMPLE. `templates/movimientos.html` solo muestra valores y usa condicionales. No hay aritmética ni filtros.
- **Reglas en models/reglas.py:** NO CUMPLE. `models/datos.py` L183-191 hace la conversión de signo y el mapeo de tipo para el CSV. Eso es una regla del negocio fuera de `reglas.py`.

### Resumen

- Criterios que cumplen: **3** (1.1, 1.2 y 1.3). Todos se ven en el código, pero ninguno se probó en el navegador.
- Criterios que no cumplen: **0**.
- Si el criterio 1.3 se lee como "la lista del mes", no cumple para los extractos de otros meses. Se considera cumplido porque la sección "Por clasificar" de la misma página muestra esos movimientos.

### Defectos, del más grave al menos grave

1. **Clasificar lleva a una plantilla que no existe (alto, sigue igual).** `controllers/movimientos.py` L158 y L167 renderizan `clasificar.html`, y `templates/` solo tiene `base.html` y `movimientos.html`. Cada clic en "Clasificar" (`templates/movimientos.html` L165) da error 500.
   - Pasos: importar un CSV, clic en "Clasificar" de una fila.
2. **Importación de otros meses y fechas mal formadas no aparece en la lista del mes (medio-alto, 1.3).** La redirección de `importar_csv` no lleva `mes` ni `anio` (`controllers/movimientos.py` L131-133). Y `datos.py` L183 no valida la fecha: una fecha mal formada queda sin mes y no aparece en ninguna lista.
   - Pasos: importar el CSV de 2026-10 y mirar la lista de diciembre. Las filas no están ahí; solo aparecen en "Por clasificar".
3. **Reglas del negocio fuera de models/reglas.py (medio-alto, sigue igual).** `models/datos.py` L183-191: conversión de signo, mapeo de tipo y validación de filas CSV. La importación tampoco valida descripciones vacías ni fechas futuras.
4. **"por_clasificar" como categoría (medio, sigue igual + nuevo).** `models/datos.py` L197 guarda la categoría literal `"por_clasificar"`, que no está en el catálogo de SPEC.md §6. `models/reglas.py` L18 y L89 la aceptan en el formulario manual. Un POST con esa categoría se guarda como "clasificado", con una categoría fuera de catálogo.
5. **Riesgo de codificación en la importación (medio, no verificable).** `models/datos.py` L177 abre el archivo en UTF-8. Un extracto con BOM o Windows-1252 da el error genérico. Los CSV de `Insumos/` sí son UTF-8 sin BOM.
6. **Mensaje de error de importación genérico y duplicados (bajo, sigue igual).** `controllers/movimientos.py` L134-135 oculta la causa. Importar dos veces duplica las filas.
7. **Validación del navegador antes que la de la app (bajo, sigue igual).** `templates/movimientos.html` L55, L64 y L67 (`required`, `min="0"`).
8. **Etiqueta sin asociar al campo (bajo, sigue igual).** `templates/movimientos.html` L71: `for="categor&iacute;a"` no coincide con `id="categoria"` (L72). El clic en la etiqueta no enfoca el campo.
9. **No hay enlaces para cambiar de mes (bajo, nuevo).** La lista solo cambia si se escribe `?mes=&anio=` en la URL.
10. **Reglas en el controlador (bajo, nuevo).** `controllers/movimientos.py` L85 fija el estado "clasificado" y L24-35 valida rangos de la URL. Ver la regla de AGENTS.md arriba.

### Estado de los defectos de la revisión 1

- **Defecto 1 (clasificar.html):** sigue igual (defecto 1 de esta revisión).
- **Defecto 2 (movimientos de otros meses):** cambió. Los movimientos guardados a mano ya aparecen, porque el guardado redirige a su mes. Sigue abierto para los importados de otros meses (defecto 2 de esta revisión) y falta la navegación entre meses (defecto 9).
- **Defecto 3 (reglas fuera de reglas.py):** sigue igual (defecto 3).
- **Defecto 4 (por_clasificar válido en el formulario):** sigue igual (defecto 4).
- **Defecto 5 (codificación):** sigue igual, no verificable (defecto 5).
- **Defecto 6 (mensaje genérico y duplicados):** sigue igual (defecto 6).
- **Defecto 7 (validación del navegador):** sigue igual (defecto 7).
- **Defecto 8 (etiqueta):** sigue igual (defecto 8).

Ningún defecto de la revisión 1 desapareció por completo. El defecto 2 quedó resuelto solo para el guardado manual.

---

## Revisión 1 (anterior, antes de la corrección)

- Criterios: 1.1 NO CUMPLE, 1.2 CUMPLE, 1.3 CUMPLE.
- Defecto principal: el criterio 1.1 fallaba porque la lista solo mostraba el mes actual. Ya se corrigió en `controllers/movimientos.py`.

---

# QA: Historia 2 (criterios 2.1, 2.2 y 2.3)

Revisión hecha leyendo el código y los documentos. No se ejecutó la app ni se hicieron clics en el navegador. Se leyó `datos.db` solo en modo lectura. No se editó ningún archivo.

## Criterios

**2.1 NO CUMPLE**
- Evidencia: `controllers/resumen.py` L29-39 lee el ingreso neto con `datos.obtener_ingreso_neto`. `templates/resumen.html` L17-25 lo muestra. Pero no existe ruta ni formulario para ingresarlo. Las rutas son `/`, `/movimientos`, `/movimientos/importar` y `/movimientos/clasificar/<id>`. `models/datos.py` L133-148 tiene `guardar_ingreso_neto`, pero ningún controlador la llama. `templates/movimientos.html` no tiene ningún campo de ingreso neto. La tabla `configuracion_mes` de `datos.db` está vacía.
- Resultado real: la página muestra "Sin dato" y las tarjetas muestran "—". Sin ingreso neto, los porcentajes no se pueden calcular.
- Pasos:
  1. Ejecutar `python app.py` y abrir http://localhost:5000/.
  2. Mirar la tarjeta "Ingreso neto del mes". Esperado: un monto. Real: "Sin dato" y el aviso "Aún no has ingresado tu ingreso neto del mes".
  3. Buscar un campo o botón para escribir el ingreso neto. Real: no existe.

**2.2 NO CUMPLE**
- Evidencia: el umbral está bien en `models/reglas.py` L151-153 (`<= 50` verde, `> 50` rojo). Pero cuando hay ingreso y no hay gastos clasificados, el semáforo queda gris. Eso pasa en `reglas.py` L211-214 y L219-221. Según el criterio, 0 % no supera el 50 %, así que debería ser verde. `templates/resumen.html` L39 usa las clases `semaforo-verde`, `semaforo-rojo` y `semaforo-gris` de `static/estilos.css` L354-376.
- Pasos (con un ingreso cargado fuera de la app, por ejemplo con DB Browser for SQLite sobre una copia de `datos.db`):
  1. Abrir http://localhost:5000/movimientos. Registrar un gasto con categoría Esenciales, tipo Gasto, valor 850000 y fecha de hoy. Clic en "Guardar movimiento".
  2. Abrir http://localhost:5000/. Esperado: "Esenciales" con 47,2 % en verde, "Dentro del límite".
  3. Registrar otro gasto Esenciales de 100000. Abrir / otra vez. Esperado: rojo, "Supera el límite".
  4. Caso de borde: con ingreso cargado y sin gastos clasificados en el mes, el semáforo debe estar en verde. Real: en gris, "Sin datos".

**2.3 NO CUMPLE**
- Evidencia: los umbrales están bien en `models/reglas.py` L156-163 (disfrute `<= 30` verde; ahorro `>= 20` verde). Pero hay el mismo problema de gris en `reglas.py` L228-238 y L245-255. Además, `reglas.py` L203-204 pone el ahorro en 0 cuando no hay gastos, aunque con ingreso cargado el ahorro debería ser el 100 %. Eso también da gris en vez de verde.
- Pasos (mismo escenario de 2.2):
  1. Con ingreso neto de 1800000 y esenciales de 850000, registrar un gasto Disfrute de 400000. Abrir /. Esperado: disfrute 22,2 % en verde.
  2. Cambiar el disfrute a 600000 (registrar otro gasto de 200000). Esperado: disfrute 33,3 % en rojo, "Supera el límite".
  3. Con esenciales 850000 y disfrute 600000, el ahorro es 350000, o sea 19,4 %. Esperado: rojo, "Por debajo del mínimo".
  4. Caso de borde: con ingreso cargado y sin gastos, el disfrute y el ahorro deben estar en verde. Real: gris, "Sin datos". En ahorro se muestra "0,0 %" aunque debería ser 100 %.

### Reglas de AGENTS.md

- **Solo `models/datos.py` usa sqlite3: CUMPLE.** Una búsqueda de `sqlite3` en todos los `.py` y `.html` encuentra solo `models/datos.py` L3, L7, L17 y L18.
- **Controladores sin SQL: CUMPLE.** En `controllers/` no hay `execute`, `SELECT`, `INSERT` ni `UPDATE`.
- **Controladores sin cálculos del negocio: NO CUMPLE (leve).** `controllers/movimientos.py` L85 fija el estado "clasificado" y L24-35 valida rangos de la URL. `controllers/resumen.py` solo llama a `reglas` y no tiene aritmética.
- **Plantillas sin cálculos: CUMPLE.** `templates/resumen.html` solo muestra valores y usa `or "—"` como respaldo de presentación.
- **Reglas del negocio en `models/reglas.py`: NO CUMPLE.** `models/datos.py` L185-186 filtra "gasto y clasificado" en SQL. `models/datos.py` L240-248 convierte el signo del CSV y decide el tipo.

### Resumen

- Criterios que cumplen: **0 de 3**.
- Criterios que no cumplen: **3 de 3** (2.1, 2.2 y 2.3).
- La lógica de los umbrales (50 %, 30 % y 20 %) está bien en `models/reglas.py`. Lo que falla es la entrada del ingreso neto y el manejo de los casos sin datos.

### Defectos, del más grave al menos grave

1. **No hay forma de ingresar el ingreso neto (alto, bloquea 2.1, 2.2 y 2.3).** No hay ruta ni formulario. `datos.guardar_ingreso_neto` no se llama desde ningún controlador. `datos.db` no tiene filas en `configuracion_mes`. SPEC.md §8 pregunta 2 y PLAN.md §4 decisión 1 dicen que el usuario lo ingresa a mano.
2. **Semáforos en gris cuando deberían ser verdes (medio-alto, 2.2 y 2.3).** Con ingreso cargado y sin gastos, `models/reglas.py` L203-204 y L211-255 ponen gris en vez de verde. El ahorro en ese caso debería ser el 100 % y se muestra como "0,0 %".
3. **Gastos "por_clasificar" fuera del resumen (medio).** `models/datos.py` L185-186 solo cuenta los gastos clasificados. En `datos.db` hay 19 gastos por clasificar en 2026-12 por $4.007.900. No entran al 50/30/20. Esto subestima esenciales y disfrute, y sobrestima el ahorro. La pantalla no avisa de esto.
4. **Reglas del negocio fuera de `models/reglas.py` (medio, QA defecto 3).** `models/datos.py` L185-186 (filtro del resumen) y L240-248 (signo del CSV).
5. **No hay enlace a la página de inicio (bajo).** `templates/base.html` L13 solo enlaza a `/movimientos`. Para llegar a `/` hay que escribir la URL. `base.html` es parte del kit y no debe reescribirse.
6. **Reglas en el controlador (bajo, QA defecto 10).** `controllers/movimientos.py` L85.

### Defectos de la revisión 2 (historia 1): siguen igual

1. `clasificar.html` no existe. `controllers/movimientos.py` L158 y L167 lo renderizan. **Sigue igual (alto).**
2. La redirección de `importar_csv` no lleva `mes` ni `anio` (`controllers/movimientos.py` L131-133). **Sigue igual.**
3. Reglas fuera de `reglas.py` (`models/datos.py` L240-248). **Sigue igual.**
4. `"por_clasificar"` en las categorías válidas (`models/reglas.py` L18). **Sigue igual.**
5. Codificación UTF-8 en la importación (`models/datos.py` L234). **Sigue igual, no verificable en navegador.**
6. Mensaje de error genérico y duplicados al importar dos veces (`controllers/movimientos.py` L134-135). **Sigue igual.**
7. Validación del navegador antes que la de la app (`templates/movimientos.html` L44, L55, L64 y L67). **Sigue igual.**
8. Etiqueta sin asociar (`templates/movimientos.html` L71 y L72). **Sigue igual.**
9. No hay enlaces para cambiar de mes en `templates/movimientos.html`. **Sigue igual.**
10. Reglas en el controlador (`controllers/movimientos.py` L85). **Sigue igual.**

---

# QA: Revisión final de la versión estable (historias 1 y 2)

Revisión hecha leyendo el código y los documentos. No se ejecutó la app ni se hicieron clics en el navegador. No se editó ningún archivo.

## Criterios

- **1.1 CUMPLE.** `controllers/movimientos.py` L64-95 guarda y redirige al mes de la fecha guardada. L42-47 lee `mes` y `anio`. `models/datos.py` L73-92 filtra por `strftime`.
- **1.2 CUMPLE (con reserva).** `models/reglas.py` L51-107 valida. `controllers/movimientos.py` L68-76 no guarda si hay errores. Reserva: en valor vacío o negativo, el navegador muestra su propio mensaje (`movimientos.html` L67 y L70).
- **1.3 CUMPLE (con reservas).** `controllers/movimientos.py` L118-140 y `models/datos.py` L226-260: separador `;`, gastos en positivo, estado "por_clasificar". Reservas: los meses distintos no aparecen en la lista del mes (`movimientos.py` L131-133); el CSV se lee solo como UTF-8 sin BOM (`datos.py` L234).
- **2.1 CUMPLE (con reserva).** `controllers/resumen.py` L24-64 muestra el ingreso y tiene la ruta POST `/ingreso-neto`. `reglas.py` L124-139 valida. `datos.py` L133-148 guarda. Reserva: sin ingreso, la página muestra "Sin dato" y "—"; SPEC §8 pregunta 5 sigue sin respuesta formal.
- **2.2 CUMPLE (con reservas).** `models/reglas.py` L170-172 y L207-220: con ingreso y sin gastos, verde. Sin ingreso, gris. Reservas: sin ingreso el semáforo queda gris (SPEC no lo define); los gastos "por_clasificar" no entran al cálculo (`datos.py` L185-186).
- **2.3 CUMPLE (con reservas).** `models/reglas.py` L175-182 y L161-167: umbrales correctos y ahorro = ingreso − esenciales − disfrute − imprevistos. Se muestra un semáforo por categoría; SPEC dice "ese semáforo" en singular, pero §6 pide uno por categoría.

## Reglas de AGENTS.md

- **Solo models/datos.py usa sqlite3: CUMPLE.** `import sqlite3` solo en `models/datos.py` L7.
- **Controladores sin SQL: CUMPLE.**
- **Controladores sin cálculos del negocio: NO CUMPLE (leve).** `controllers/movimientos.py` L85 fija el estado "clasificado" y L27-35 valida rangos de la URL. `controllers/resumen.py` L56 decide el mes con `date.today()`.
- **Plantillas sin cálculos: CUMPLE.**
- **Reglas del negocio en models/reglas.py: NO CUMPLE.** `models/datos.py` L185-186 (filtro de gastos clasificados) y L240-248 (signo y tipo del CSV).

## Revisiones pedidas

- **POST /ingreso-neto:** valida y guarda bien. Si falla, muestra el error (`resumen.html` L33-37). Caso de borde: en un campo `type="number"`, "1.800.000" (formato colombiano) llega vacío y la app responde "El ingreso neto es obligatorio.", que confunde. No se probó en navegador.
- **/movimientos/clasificar/<id>:** `templates/clasificar.html` existe y usa endpoints válidos. Falta la prueba en navegador.
- **Despliegue en PythonAnywhere:** `app` está a nivel de módulo (`app.py` L14), `requirements.txt` solo tiene `flask`, no hay CDN ni scripts externos, y la base usa ruta absoluta (`datos.py` L10-13). Riesgos a verificar: `models/` y `controllers/` no tienen `__init__.py`; el `ON CONFLICT` necesita SQLite 3.24 o superior.

## Estado de los defectos abiertos

Historia 1:
1. `clasificar.html` no existe → **CERRADO** en código. Falta prueba en navegador.
2. Importación sin `mes`/`anio` en la redirección → **ABIERTO** (`controllers/movimientos.py` L131-133).
3. Reglas fuera de reglas.py → **ABIERTO** (`datos.py` L185-186 y L240-248).
4. "por_clasificar" como categoría válida → **ABIERTO** (`reglas.py` L19; `movimientos.py` L157).
5. Codificación UTF-8 sin BOM → **ABIERTO** (`datos.py` L234).
6. Mensaje genérico y duplicados al importar → **ABIERTO** (`movimientos.py` L134-135).
7. Validación del navegador antes que la de la app → **ABIERTO** (`movimientos.html` L67 y L70).
8. Etiqueta sin asociar → **ABIERTO** (`movimientos.html` L74-75).
9. Sin enlaces para cambiar de mes → **ABIERTO**.
10. Reglas en el controlador → **ABIERTO** (`movimientos.py` L85).

Historia 2:
1. No hay forma de ingresar el ingreso neto → **CERRADO** en código.
2. Semáforos en gris cuando deberían ser verdes → **CERRADO** en código.
3. Gastos "por_clasificar" fuera del resumen → **ABIERTO** (`datos.py` L185-186). La pantalla no avisa.
4. Reglas fuera de reglas.py → **ABIERTO**.
5. Sin enlace a la página de inicio en la barra → **PARCIAL**. Hay enlaces "Ir al resumen" y "Registrar movimientos", pero `base.html` L13 sigue sin enlace a `/`.
6. Reglas en el controlador → **ABIERTO**.

## Defectos nuevos y de despliegue

11. Tipo vacío aceptado al validar (bajo). `reglas.py` L94 solo valida si hay tipo. El navegador lo impide, pero una petición manual lo guardaría.
12. Formulario de ingreso neto no conserva lo escrito y se reenvía al recargar (bajo). `resumen.html` L47 y `resumen.py` L60-61.
13. Porcentaje con un decimal y semáforo con valor exacto (bajo). Ejemplo: 50,04 % se muestra "50,0 %" en rojo (`reglas.py` L153 y L286).
14. Clave de sesión fija en el código (bajo). `app.py` L15. No hay sesiones en uso.
15. `datos.db` está en el repositorio con datos de prueba, y faltan los `__init__.py` (verificar en PythonAnywhere).
16. BITACORA.md tiene caracteres dañados por la codificación (bajo, documentación).

## Resumen

- Criterios que cumplen: **6 de 6** (1.1, 1.2, 1.3, 2.1, 2.2, 2.3), todos con reservas.
- Criterios que no cumplen: **0**.
- Ningún criterio se probó en el navegador.

Defectos principales, del más grave al menos grave:
1. Gastos importados sin clasificar no entran al resumen, y la pantalla no avisa (alto).
2. Importación de CSV frágil: BOM o Windows-1252 fallan sin explicación; importar dos veces duplica filas (medio-alto).
3. Importaciones de otros meses no aparecen en la lista del mes (medio).
4. El ingreso con punto de miles da un error engañoso (medio).
5. Reglas del negocio fuera de reglas.py (medio).

## ¿Está lista para una primera versión estable en PythonAnywhere?

**No, todavía no.** La estructura sirve para desplegar, pero antes conviene cerrar los defectos 1, 2 y 4, y hacer una prueba de clics en el navegador sobre una copia de `datos.db`.
