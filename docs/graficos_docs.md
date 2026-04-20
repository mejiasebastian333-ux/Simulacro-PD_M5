# Justificacion de Graficos - Ejercicio 5

## Criterio analitico general
Para este ejercicio se tomaron como base las tablas cargadas en PostgreSQL a traves del esquema estrella. Los KPI comerciales principales excluyen ordenes con estado `Cancelled`, porque el objetivo es representar revenue efectivo y no solo actividad operativa.

## 1. Top 10 SKU por revenue
Grafico propuesto: barras horizontales.

Justificacion:
Este grafico es el mas adecuado porque compara categorias discretas con nombres de SKU relativamente largos. Las barras horizontales facilitan la lectura de etiquetas y permiten ordenar visualmente del mayor al menor ingreso, lo que hace mas rapido identificar los productos lideres.

## 2. Ventas totales por mes
Grafico propuesto: linea temporal.

Justificacion:
Se eligio una linea porque la pregunta busca mostrar evolucion en el tiempo. Este tipo de visualizacion permite ver tendencia, estacionalidad y meses pico con mas claridad que un grafico de barras, especialmente cuando el eje horizontal representa una secuencia cronologica.

## 3. Ticket promedio por categoria
Grafico propuesto: barras verticales.

Justificacion:
Se usan barras verticales porque el analisis compara categorias discretas y busca destacar diferencias de magnitud entre ellas. Es un formato claro para comunicar cual categoria genera mayor ticket promedio y cual queda rezagada.

## 4. Revenue por canal de venta
Grafico propuesto: barras verticales.

Justificacion:
Se eligieron barras en lugar de grafico de torta o dona porque permiten comparar valores absolutos con mayor precision. Dado que el objetivo es evaluar que canal genera mas ingresos, la comparacion por altura es mas efectiva y menos ambigua que la comparacion por angulos o areas.

## Conclusion
La seleccion de graficos prioriza claridad, rapidez de lectura y alineacion con la naturaleza de cada pregunta:
- comparacion entre categorias: barras
- evolucion temporal: linea
- analisis de magnitud por canal o producto: barras ordenadas
