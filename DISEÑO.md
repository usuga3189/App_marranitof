# DISEÑO.md

Kit de diseño de la app de finanzas personales.
Este documento describe los componentes visuales que usan las plantillas de la app.
No se reescribe static/estilos.css ni templates/base.html; las páginas nuevas los usan tal como están.

## Colores
- Fondo de página: #f5f7fa (gris muy claro)
- Superficie y tarjetas: #ffffff (blanco)
- Texto principal: #1f2937
- Texto secundario: #6b7280
- Primario: #2563eb (azul)
- Primario oscuro: #1d4ed8
- Éxito: #15803d (verde)
- Error: #dc2626 (rojo)
- Borde suave: #e5e7eb

## Componentes
1. Encabezado (navbar): barra blanca con sombra, nombre de la app y enlace a Movimientos.
2. Tarjeta de indicador: fondo blanco, borde redondeado, sombra suave, número grande y etiqueta.
3. Formulario: campos apilados en una columna, etiqueta arriba del input/select, ancho completo, botón primario.
4. Importador: campo tipo file con accept=".csv", botón primario y nota de formato (separador punto y coma).
5. Lista: tabla con cabecera de fondo suave, filas zebra, celdas alineadas y badges de estado.
6. Mensaje de error: fondo rojo claro, borde rojo, texto rojo.
7. Mensaje de éxito: fondo verde claro, borde verde, texto verde.
8. Barra de progreso: fondo gris con relleno de color (para semáforos de la regla 50/30/20).
9. Badge: píldora redondeada pequeña con color de fondo según estado/categoría.

## Adaptabilidad (celular)
- En pantallas <= 600 px todo se apila en una columna.
- La tabla se envuelve en un contenedor con desplazamiento horizontal para no romperse en celular.
