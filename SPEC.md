# SPEC.md

Especificación de la app de finanzas personales.
Fuente: idea del equipo humano + reglas del negocio de NEGOCIO.md.

## 1. Problema

Una persona que vive de su sueldo no sabe en qué se le va la plata ni si está ahorrando lo suficiente, y lo lleva en la cabeza o en notas del celular. Necesita una app sencilla, de una sola persona, para registrar ingresos y gastos y ver cada mes si su plata está sana.

## 2. Usuarios

Una sola persona que administra sus finanzas personales. Usa la app desde su computador en el navegador, en http://localhost:5000.

## 3. Historias de usuario

1. Como persona que lleva sus finanzas personales, quiero registrar ingresos y gastos con fecha, descripción, valor y categoría, a mano o importando un CSV del banco, para tener todo mi dinero controlado en un solo lugar.
2. Como usuario, quiero ver el resumen del mes con el desglose de esenciales, disfrute y ahorro frente a la regla 50/30/20 y un semáforo por categoría, para saber si mi plata está sana.
3. Como usuario, quiero ver cuántos meses de gastos esenciales cubre mi colchón o fondo de emergencia, para saber si estoy protegido ante imprevistos.

## 4. Criterios de aceptación

Historia 1:
1.1 CUANDO el usuario abre /movimientos y envía el formulario con fecha, descripción, valor y categoría válidos EL SISTEMA DEBE guardar el movimiento y mostrarlo en la lista de movimientos.
1.2 SI el usuario deja vacío el valor, la descripción o la categoría, o elige una fecha futura, o escribe un monto negativo ENTONCES EL SISTEMA DEBE mostrar un mensaje de error y no guardar el movimiento.
1.3 CUANDO el usuario sube un archivo CSV con separador punto y coma y columnas fecha, descripcion, valor y saldo EL SISTEMA DEBE importar los movimientos marcados como "por clasificar" y mostrarlos en la lista.

Historia 2:
2.1 CUANDO el usuario abre la página de inicio EL SISTEMA DEBE mostrar el ingreso neto del mes y los porcentajes de esenciales, disfrute y ahorro e inversión frente al ingreso neto.
2.2 CUANDO los gastos esenciales superan el 50 % del ingreso neto EL SISTEMA DEBE mostrar el semáforo de esenciales en rojo; si no superan el 50 %, EL SISTEMA DEBE mostrarlo en verde.
2.3 CUANDO el disfrute supera el 30 % o el ahorro e inversión es menor al 20 % del ingreso neto EL SISTEMA DEBE mostrar ese semáforo en rojo; si no, EL SISTEMA DEBE mostrarlo en verde.

Historia 3:
3.1 CUANDO el usuario abre la página de inicio EL SISTEMA DEBE mostrar el total del colchón y la cantidad de meses de gastos esenciales que cubre.
3.2 SI el colchón no alcanza los 3 meses de gastos esenciales ENTONCES EL SISTEMA DEBE mostrar un aviso de que falta para completar el mínimo del colchón.
3.3 CUANDO el usuario registra un gasto clasificado como imprevisto EL SISTEMA DEBE restarlo del ahorro del mes y no contarlo como esencial ni como disfrute.

## 5. Alcance

Entra en la versión 1:
- Registro manual de ingresos y gastos con fecha, descripción, valor y categoría.
- Importación manual de extracto bancario en CSV (separador punto y coma).
- Lista de movimientos con los importados marcados "por clasificar".
- Resumen del mes en la página de inicio con regla 50/30/20 y semáforo verde/rojo por categoría.
- Estado del colchón de emergencia (meses de gastos esenciales cubiertos).
- Una sola persona, un dispositivo, sin usuarios ni contraseñas, sin IA.

No entra en la versión 1:
- Usuarios y contraseñas, varios dispositivos.
- Pagos, transferencias o conexión automática con bancos.
- Múltiples cuentas o bolsillos aparte.
- Metas de ahorro personalizadas, recordatorios por correo o WhatsApp.
- Reportes de varios meses comparativos y gráficos.
- Recomendaciones de inversión o de productos financieros.

## 6. Datos

movimientos: id, fecha, descripcion, valor (COP), categoria (esenciales, disfrute, ahorro, colchón, renta fija, renta variable, imprevistos), tipo (ingreso/gasto), estado_clasificacion (clasificado / por_clasificar).
configuracion_mes: mes, año, ingreso_neto (base para los porcentajes de la regla 50/30/20).

## 7. Definición de terminado

Todos los criterios de aceptación cumplen. Los datos siguen guardados al cerrar la app y volver a abrirla. La app arranca sin errores con python app.py.

## 8. Preguntas abiertas

1. ¿Se confirma que la importación manual de CSV (archivo descargado del banco) está dentro de la versión 1, si NEGOCIO.md deja la importación de extractos para después?
2. ¿Cómo se define el ingreso neto del mes: se ingresa a mano (sueldo bruto y descuentos de salud y pensión) o se calcula sumando los movimientos registrados como ingreso?
3. ¿El valor de los gastos en el CSV viene en negativo y el sistema lo convierte a positivo al guardar, o se guarda con el signo original?
4. ¿El colchón se alimenta de movimientos categorizados como "colchón" o es un monto aparte que el usuario ingresa?
5. ¿Qué se muestra en el resumen cuando el mes aún no tiene movimientos?
