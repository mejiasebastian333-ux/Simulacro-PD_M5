# Reporte EDA - RetailCo

## Objetivo
Evaluar la estructura, completitud y consistencia del dataset `amazon_sale_report.csv` antes del proceso de limpieza y carga a PostgreSQL. El propósito de este ejercicio es detectar riesgos que puedan afectar el análisis de negocio, el modelado dimensional y la calidad del Data Warehouse.

## Resumen del dataset
- Archivo analizado: `data/amazon_sale_report.csv`
- Total de filas: 128,975
- Total de columnas: 24
- Fuente oficial para el ejercicio 3: `Amazon Sale Report.csv`

## Problemas de calidad encontrados

### 1. La columna `Date` está en tipo texto y no en tipo fecha
**Qué es:** Pandas detecta `Date` como `object`, no como `datetime`.

**Impacto potencial:** Este problema impide hacer análisis temporales robustos por mes, trimestre o semana sin una conversión previa. También afectaría directamente la construcción de `dim_time` en el ejercicio 4, donde la fecha debe descomponerse en atributos analíticos.

**Acción sugerida:** Convertir `Date` con el formato correcto (`%m-%d-%y`) y validar registros no convertibles.

### 2. `ship-postal-code` tiene un tipo incorrecto para su naturaleza de negocio
**Qué es:** La columna fue interpretada como `float64`.

**Impacto potencial:** Un código postal no es una medida numérica sino un identificador. Al tratarlo como número se pueden perder ceros a la izquierda y se dificulta su manejo como atributo descriptivo. Además, si se usara en joins o segmentaciones geográficas, este tipo podría introducir inconsistencias.

**Acción sugerida:** Convertirla a texto si se decide conservarla. En este proyecto ya se había considerado excluirla del modelo estrella por no aportar valor ejecutivo.

### 3. Existen columnas con alto porcentaje de nulos
**Qué es:** Las columnas con más afectación son:
- `fulfilled-by`: 69.55%
- `promotion-ids`: 38.11%
- `Unnamed: 22`: 38.03%
- `Amount`: 6.04%
- `currency`: 6.04%
- `Courier Status`: 5.33%

**Impacto potencial:** Los nulos afectan tanto la calidad analítica como la consistencia de la carga. En particular:
- `Amount` nulo compromete métricas de revenue.
- `currency` nula impide interpretar correctamente los montos.
- `promotion-ids` y `Unnamed: 22` tienen poco valor analítico y añaden ruido.
- `fulfilled-by` puede ser relevante operativamente, pero con ese nivel de nulos requiere una estrategia clara antes de usarla.

**Acción sugerida:** Definir por columna si se elimina, se conserva con nulos o se imputa según el caso de uso.

### 4. Hay registros con `Qty = 0` y con `Amount` nulo
**Qué es:** Se detectaron:
- 12,807 registros con `Qty` igual a cero
- 7,795 registros con `Amount` nulo

**Impacto potencial:** Estas filas pueden sesgar indicadores clave como ventas totales, ticket promedio y desempeño por producto. El análisis inicial sugiere que muchos de estos casos están asociados a órdenes canceladas, por lo que no deben mezclarse sin criterio con ventas efectivas.

**Acción sugerida:** Segmentar por `Status` antes de decidir si se excluyen o se mantienen para análisis operativos.

### 5. No hay duplicados exactos de fila completa, pero sí repeticiones que deben revisarse
**Qué es:**
- Duplicados exactos de fila completa: 0
- Duplicados por `Order ID`: 8,597
- Duplicados por `Order ID` + `SKU`: 7

**Impacto potencial:** La repetición de `Order ID` no implica necesariamente error porque una orden puede contener varias líneas de producto. Sin embargo, los 7 duplicados por `Order ID` + `SKU` sí merecen revisión, porque podrían representar carga duplicada o inconsistencias de detalle.

**Acción sugerida:** En el ejercicio 4, validar si esos casos son verdaderos duplicados o transacciones repetidas por un cambio de estado.

### 6. La columna `Sales Channel ` tiene un espacio final en el nombre
**Qué es:** El nombre real de la columna incluye un espacio al final: `Sales Channel `.

**Impacto potencial:** Esto puede causar errores silenciosos en código, filtros, joins o transformaciones si se referencia como `Sales Channel` sin el espacio. Es un problema pequeño, pero frecuente en pipelines.

**Acción sugerida:** Normalizar los nombres de columnas al inicio del proceso de limpieza.

## ¿Qué columnas tienen el tipo de dato incorrecto y por qué eso es crítico?

Las columnas más relevantes con tipo incorrecto o técnicamente problemático son:

- `Date`: está como texto y debería convertirse a fecha. Es crítico porque la dimensión de tiempo y los análisis mensuales dependen de esta transformación.
- `ship-postal-code`: está como `float64`, pero debería tratarse como texto si se conserva. Es crítico porque un identificador geográfico no debe manejarse como métrica.
- `Unnamed: 22`: aparece como `object` con contenido inconsistente y sin valor de negocio claro. Es crítico porque introduce ruido y puede contaminar procesos automáticos.

## Conclusión
El dataset es utilizable para el proyecto, pero no debe cargarse directamente a PostgreSQL sin una fase previa de limpieza. Los principales riesgos están en los tipos de dato, los nulos de columnas clave, los registros con `Qty = 0` o `Amount` faltante y algunos problemas de estructura como columnas residuales o nombres mal normalizados.

Este EDA deja una base clara para el ejercicio 4: convertir fechas, definir reglas para nulos, revisar duplicados por granularidad correcta y separar cuidadosamente órdenes canceladas de ventas efectivas.
