# 📋 Flujo Detallado de Desarrollo - Prueba RetailCo (100 puntos + 2 bono)

## 🎯 Resumen General

Esta prueba es un **proyecto integral de Analytics** donde cada ejercicio consume el output del anterior. El flujo es lineal y acumulativo: no puedes saltarte pasos sin romper las dependencias.

**Tiempo Total Estimado:** 4-5 horas  
**Dataset:** [E-Commerce Sales Dataset (Kaggle)](https://www.kaggle.com/datasets/thedevastator/unlock-profits-with-e-commerce-sales-data)  
**128.975 filas, 31 columnas**

---

## 📊 Mapa Visual del Flujo

```
┌─────────────────────────────────────────────────────────────────┐
│  Dataset CSV (Kaggle) - 128.975 registros, 31 columnas         │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
        ╔════════════════════════════════════════════════╗
        ║  FASE 1: MODELADO (Diseño de BD)             ║  [10 pts]
        ║  Ejercicio 1: Esquema Estrella en PostgreSQL  ║
        ╚────────────────────┬──────────────────────────╝
                             ↓
        ╔════════════════════════════════════════════════╗
        ║  FASE 2: EXTRACCIÓN PURA (Python)            ║  [10 pts]
        ║  Ejercicio 2: Lectura CSV + Validación       ║
        ╚────────────────────┬──────────────────────────╝
                             ↓
        ╔════════════════════════════════════════════════╗
        ║  FASE 3: EXPLORACIÓN (EDA)                   ║  [10 pts]
        ║  Ejercicio 3: Análisis de Calidad de Datos   ║
        ╚────────────────────┬──────────────────────────╝
                             ↓
        ╔════════════════════════════════════════════════╗
        ║  FASE 4: TRANSFORMACIÓN (Limpieza + Carga)   ║  [10 pts]
        ║  Ejercicio 4: Carga en PostgreSQL            ║
        ╚────────────────────┬──────────────────────────╝
                             ↓ (Datos limpios en PostgreSQL)
        ╔════════════════════════════════════════════════╗
        ║  FASE 5: ANÁLISIS (Pandas + SQL)             ║  [12+12 pts]
        ║  Ejercicio 5: Consultas de Negocio           ║
        ║  Ejercicio 7: SQL Avanzado + CTEs            ║
        ╚────────────────┬───────────────────────────────╝
                         ↓
        ╔════════════════════════════════════════════════╗
        ║  FASE 6: AUTOMATIZACIÓN (Pipeline ETL)       ║  [12 pts]
        ║  Ejercicio 6: Orquestación + Reproducibilidad║
        ╚────────────────┬───────────────────────────────╝
                         ↓
        ╔════════════════════════════════════════════════╗
        ║  FASE 7: VISUALIZACIÓN (Power BI)            ║  [12 pts]
        ║  Ejercicio 8: Dashboard Ejecutivo            ║
        ╚────────────────┬───────────────────────────────╝
                         ↓
        ╔════════════════════════════════════════════════╗
        ║  FASE 8: COMUNICACIÓN (Storytelling)         ║  [12 pts]
        ║  Ejercicio 9: Presentación 5 slides + PDF    ║
        ╚════════════════════════════════════════════════╝
```

---

## 🚀 Paso a Paso Detallado

### **FASE 1: MODELADO OLAP - Ejercicio 1 (10 puntos)**

**Objetivo:** Diseñar la estructura de base de datos ANTES de cargar datos.

**¿Qué debes hacer?**

1. **Analizar el dataset de Kaggle:**
   - Identifica qué columnas son métricas (numéricas) → tabla de hechos
   - Identifica qué columnas son atributos categóricos → dimensiones

2. **Diseñar el esquema estrella con estas tablas obligatorias:**
   - `fact_ventas` → métricas: `amount`, `qty`, `ticket_promedio`
   - `dim_producto` → SKU, nombre, categoría, talla
   - `dim_cliente` → información del comprador
   - `dim_envio` → canal de servicio, estado, ciudad, país
   - `dim_tiempo` → fecha, mes, trimestre, año, semana

3. **Entregar:**
   - 📄 `schema.sql` con todas las CREATE TABLE
     - PKs en cada dimensión (SERIAL PRIMARY KEY)
     - FKs en fact_ventas referenciando cada dimensión
     - Tipos de datos correctos (VARCHAR, INT, DECIMAL, DATE)
     - Al menos 1 índice en fact_ventas (fecha)
   - 🖼️ `star_schema.png` → diagrama visual (dbdiagram.io, draw.io)
   - 📝 `docs/modelado_docs.md` con respuestas a:
     - ¿Por qué esquema estrella y no snowflake?
     - OLTP vs OLAP: diferencias y por qué ambas?
     - ¿Qué columnas se dejaron fuera y por qué?

**Output:** Esquema validado, listo para crear las tablas en PostgreSQL.

---

### **FASE 2: EXTRACCIÓN PURA - Ejercicio 2 (10 puntos)**

**Objetivo:** Demostrar que entiendes Python a nivel fundamental.

**¿Qué debes hacer?**

1. **Crear `scripts/01_python_puro.py`:**
   - Leer CSV **SIN Pandas** (módulo `csv` solamente)
   - Almacenar en lista de diccionarios
   - Calcular total de ventas con comprensión de listas + manejo de errores
     - Contar cuántos registros fallaron al convertir a número
   - Filtrar top 5 SKU por Qty vendida
   - Exportar a `ordenes_filtradas.csv` con columnas: Order ID, SKU, Amount, Qty

2. **Validaciones:**
   - ✅ No importar Pandas, NumPy, ni librerías externas
   - ✅ Usar try/except para errores de conversión numérica
   - ✅ Imprimir en consola: total de ventas, registros con error, top 5 productos

**Output:** Archivo `ordenes_filtradas.csv` + logs en consola.

---

### **FASE 3: EXPLORACIÓN (EDA) - Ejercicio 3 (10 puntos)**

**Objetivo:** Identificar problemas de calidad de datos ANTES de cargar a BD.

**¿Qué debes hacer?**

1. **Crear `scripts/02_eda.py`:**
   - Usar Pandas (con UV + pyproject.toml)
   - Cargar dataset original (Kaggle)
   - Imprimir:
     - Shape (filas, columnas)
     - dtypes de cada columna
     - Porcentaje de nulos por columna
     - Estadísticas descriptivas de columnas numéricas
   - Identificar **al menos 3 problemas** de calidad:
     - Tipos de datos incorrectos
     - Valores nulos excesivos
     - Valores imposibles (ej: cantidad negativa)
     - Duplicados
     - Inconsistencias de formato

2. **Crear `docs/eda_reporte.md`:**
   - Documentar cada problema: qué es, dónde está, impacto
   - Responder: ¿Qué columnas tienen tipo de dato incorrecto y por qué es crítico?

3. **Configurar UV (Python Environment Manager):**
   - Crear `pyproject.toml` con dependencias:
     ```toml
     [project]
     name = "retailco-analysis"
     version = "0.1.0"
     dependencies = ["pandas", "psycopg2", "python-dotenv"]
     ```

**Output:** Script ejecutable que identifica problemas, reporte en markdown.

---

### **FASE 4: TRANSFORMACIÓN & CARGA - Ejercicio 4 (10 puntos)**

**Objetivo:** Limpiar datos y cargarlos en PostgreSQL (la tabla de hechos + dimensiones).

**Esto es el corazón del pipeline — aquí se conectan todo.**

**¿Qué debes hacer?**

1. **Crear `scripts/03_limpieza_carga.py`:**
   - **Eliminar duplicados:**
     - Imprimir cuántos eliminaste y por qué criterio
   - **Tratar nulos:**
     - Decidir por cada tipo: ¿eliminar, reemplazar o mantener?
     - Justificar en comentarios del código con criterio analítico
   - **Transformar fechas:**
     - Convertir a tipo DATE
     - Generar columnas derivadas: `mes`, `semana_del_año`, `trimestre`
   - **Crear `ticket_promedio`:**
     - `Amount / Qty` con manejo de división por cero
   - **Conectar a PostgreSQL:**
     - Usar `psycopg2`
     - Leer credenciales desde `.env` (NO hardcodeadas)
     - Ejecutar `schema.sql` si las tablas no existen
     - Cargar datos en las tablas correctas:
       - `dim_tiempo` ← fechas únicas
       - `dim_producto` ← SKU únicos
       - `dim_cliente` ← clientes únicos
       - `dim_envio` ← canales/estados únicos
       - `fact_ventas` ← todos los registros limpios
     - Imprimir al final: cuántos registros en cada tabla

2. **Crear `.env` (agregar a `.gitignore`):**
   ```
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=retailco
   DB_USER=postgres
   DB_PASSWORD=tucontraseña
   ```

3. **Crear `.gitignore`:**
   ```
   .env
   __pycache__/
   *.pyc
   .venv/
   ```

**Output:** Datos limpios en PostgreSQL, logs de cuántos registros quedaron.

**⚠️ CRÍTICO:** Este script es la fuente de verdad. Si ejecutas todos los pasos posteriores desde PostgreSQL (no desde el CSV), mantienes la consistencia.

---

### **FASE 5a: ANÁLISIS CON PANDAS - Ejercicio 5 (12 puntos)**

**Objetivo:** Responder preguntas de negocio concretas leyendo desde PostgreSQL.

**¿Qué debes hacer?**

1. **Crear `scripts/04_analisis.py`:**
   - Conectar a PostgreSQL con `psycopg2`
   - Usar `pd.read_sql()` para traer datos (NO leer CSV)
   - Calcular y mostrar en consola:
     - ✅ Top 10 SKU por revenue total
     - ✅ Ventas totales por mes
     - ✅ Ticket promedio por categoría
     - ✅ Revenue por canal de venta (ship-service-level)

2. **Crear visualizaciones en Power BI:**
   - Conectar a PostgreSQL
   - Crear 4 gráficos (en `dashboard_analisis.pbix`):
     - **Top 10 SKU por revenue** → barras horizontales
     - **Evolución mensual de ventas** → línea temporal con anotación del pico
     - **Ticket promedio por categoría** → barras verticales
     - **Revenue por canal** → tipo a tu elección

3. **Crear `docs/graficos_docs.md`:**
   - Justificar el tipo de gráfico elegido para cada pregunta
   - Ejemplo: "Usé barras porque comparo categorías discretas, no una tendencia"

**Output:** Script que imprime respuestas, Power BI con 4 visualizaciones.

---

### **FASE 5b: SQL ANALÍTICO AVANZADO - Ejercicio 7 (12 puntos)**

**Objetivo:** Escribir SQL complejo directamente sobre el esquema estrella, ejecutarlo desde Python.

**¿Qué debes hacer?**

1. **Crear `queries.sql` con 4 consultas comentadas:**

   **Query 1 — Simple (JOIN + GROUP BY):**
   ```sql
   SELECT DATE_TRUNC('month', dt.fecha) AS mes,
          SUM(fv.amount) AS total_ventas,
          COUNT(*) AS cantidad_ordenes
   FROM fact_ventas fv
   JOIN dim_tiempo dt ON fv.id_tiempo = dt.id_tiempo
   GROUP BY DATE_TRUNC('month', dt.fecha)
   ORDER BY mes;
   ```

   **Query 2 — CTE (Common Table Expression):**
   - Calcular promedio histórico de ventas por SKU
   - Filtrar SKUs cuyas ventas del último mes > promedio histórico

   **Query 3 — Vista:**
   ```sql
   CREATE OR REPLACE VIEW ventas_por_categoria AS
   SELECT dp.categoria,
          SUM(fv.amount) AS amount_total,
          SUM(fv.qty) AS qty_total,
          AVG(fv.ticket_promedio) AS ticket_promedio
   FROM fact_ventas fv
   JOIN dim_producto dp ON fv.id_producto = dp.id_producto
   GROUP BY dp.categoria;
   ```

   **Query 4 — Análisis de participación (Window Functions):**
   - Top 5 estados por revenue
   - Mostrar % del total usando `SUM() OVER()`

2. **Crear `scripts/05_sql_pandas.py`:**
   - Ejecutar las 4 queries desde Python con `pd.read_sql()`
   - Mostrar resultados como DataFrames
   - Imprimir en consola

**Output:** `queries.sql` + script que ejecuta todas las queries.

---

### **FASE 6: AUTOMATIZACIÓN (PIPELINE) - Ejercicio 6 (12 puntos)**

**Objetivo:** Automatizar todo el proceso (extracción → transformación → carga) en una función reutilizable.

**¿Qué debes hacer?**

1. **Crear `scripts/pipeline.py` con 3 funciones:**

   ```python
   def extraer(ruta_csv):
       """Lee CSV y retorna DataFrame"""
       # Usa Pandas aquí
       return df
   
   def transformar(df):
       """Aplica toda la limpieza del Ejercicio 4"""
       # Eliminar duplicados, tratar nulos, crear columnas, etc.
       return df_limpio
   
   def cargar(df_limpio, conexion_postgresql):
       """Inserta en PostgreSQL sin duplicar (Order ID)"""
       # Si Order ID ya existe, no lo duplica
       # Retorna cuántos registros se insertaron
       return registros_insertados
   ```

2. **Agregar logging:**
   - Imprimir en cada paso:
     - Registros entrantes
     - Registros después de limpieza (cuántos se eliminaron)
     - Registros insertados en BD

3. **Crear `docs/pipeline_docs.md`:**
   - ¿Este proceso es **ETL o ELT**? ¿Por qué?
     - ETL: Transform BEFORE database
     - ELT: Transform AFTER database (más moderno)
   - ¿Qué cambiaría si los datos llegaran en **streaming**?
   - ¿Qué herramienta usarías en producción? (Airflow, Prefect, dbt, etc.)

4. **Bono (+2 puntos):**
   - El pipeline se ejecuta sobre un **nuevo CSV** sin modificar código
   - Inserta correctamente en PostgreSQL
   - Power BI refleja datos actualizados automáticamente

**Output:** Función `pipeline.py` reutilizable, documentación de arquitectura.

---

### **FASE 7: VISUALIZACIÓN EJECUTIVA - Ejercicio 8 (12 puntos)**

**Objetivo:** Crear un dashboard que el director general revisar en 90 segundos.

**¿Qué debes hacer?**

1. **Crear `dashboard_ejecutivo.pbix` en Power BI:**
   - Conectar a PostgreSQL
   - Responder de un vistazo:
     - ✅ ¿Cómo van las ventas totales? (KPI card)
     - ✅ ¿Qué categoría lidera? (comparación)
     - ✅ ¿Cuál es la tendencia mensual? (línea temporal)
     - ✅ ¿Hay alguna alerta o anomalía? (bandera visual)

2. **Incluir obligatoriamente:**
   - 1 KPI card (ej: "Total Ventas: $2.5M")
   - 1 gráfico de tendencia temporal
   - 1 gráfico de comparación por categoría
   - 1 filtro interactivo (por mes, categoría, etc.)

3. **Crear `docs/dashboard_docs.md`:**
   - Justificar cada tipo de gráfico elegido
   - Documentar 3 buenas prácticas aplicadas:
     - Jerarquía visual (qué destaca primero)
     - Consistencia de colores
     - Eliminación de ruido visual

**Output:** Archivo `.pbix` + documentación de decisiones de diseño.

---

### **FASE 8: STORYTELLING CON DATOS - Ejercicio 9 (12 puntos)**

**Objetivo:** Contar una historia que lleve al negocio a una decisión.

**¿Qué debes hacer?**

1. **Crear presentación de 5 slides:**
   - **Slide 1 — Contexto:** ¿Qué pregunta de negocio estamos respondiendo?
   - **Slide 2 — Hallazgo Principal:** El insight más importante, con el gráfico que mejor lo comunica
   - **Slide 3 — Soporte:** 2 hallazgos adicionales que refuerzan o matizan
   - **Slide 4 — Alerta/Riesgo:** Algo que el negocio debería vigilar
   - **Slide 5 — Recomendación:** 1 acción concreta basada en datos

2. **Exportar como PDF** (ej: `retailco_storytelling.pdf`)

3. **Crear `docs/storytelling_docs.md`:**
   - ¿Qué tipo de pregunta respondiste?
     - Descriptiva: "¿Qué pasó?" (estado actual)
     - Diagnóstica: "¿Por qué pasó?" (causas)
     - Predictiva: "¿Qué va a pasar?" (tendencias)
   - ¿Cómo guiaste al lector hacia la conclusión?

**Output:** PDF + markdown con análisis de la narrativa.

---

## 📁 Estructura Final del Repositorio

```
retailco-analysis/
│
├── 📄 schema.sql                    ← DDL de todas las tablas
├── 📄 queries.sql                   ← 4 queries SQL comentadas
├── 🖼️  star_schema.png              ← Diagrama del esquema estrella
│
├── 📂 scripts/
│   ├── 01_python_puro.py           ← Lee CSV (Python puro)
│   ├── 02_eda.py                   ← Análisis de calidad
│   ├── 03_limpieza_carga.py        ← Limpieza + carga PostgreSQL
│   ├── 04_analisis.py              ← Consultas de negocio
│   ├── 05_sql_pandas.py            ← Ejecuta queries SQL
│   └── pipeline.py                 ← Automatiza todo
│
├── 📂 docs/
│   ├── modelado_docs.md            ← Justificación del esquema
│   ├── eda_reporte.md              ← Problemas de calidad encontrados
│   ├── graficos_docs.md            ← Justificación de gráficos (Ej 5)
│   ├── dashboard_docs.md           ← Justificación dashboard ejecutivo
│   ├── pipeline_docs.md            ← Arquitectura del pipeline
│   └── storytelling_docs.md        ← Análisis de narrativa
│
├── 📂 outputs/
│   ├── ordenes_filtradas.csv       ← Output del Ej 2
│   ├── dashboard_analisis.pbix     ← Power BI del Ej 5
│   ├── dashboard_ejecutivo.pbix    ← Power BI del Ej 8
│   └── retailco_storytelling.pdf   ← Presentación del Ej 9
│
├── 📄 pyproject.toml               ← Dependencias Python (UV)
├── 📄 .env.example                 ← Template de credenciales
├── 📄 .gitignore                   ← Excluir .env, __pycache__
├── 📄 README.md                    ← Instrucciones de reproducción
└── 📄 FLUJO_DESARROLLO.md          ← Este archivo
```

---

## ✅ Checklist de Validación

Antes de terminar cada ejercicio:

### Ejercicio 1 ✓
- [ ] `schema.sql` crea todas las 5 tablas con PKs y FKs
- [ ] `star_schema.png` es visual y está en la raíz
- [ ] `modelado_docs.md` responde las 3 preguntas

### Ejercicio 2 ✓
- [ ] `01_python_puro.py` corre sin Pandas
- [ ] `ordenes_filtradas.csv` tiene solo 4 columnas
- [ ] Imprime total de ventas y registros con error

### Ejercicio 3 ✓
- [ ] `pyproject.toml` existe con Pandas como dependencia
- [ ] `02_eda.py` imprime shape, dtypes, porcentaje de nulos
- [ ] `eda_reporte.md` documenta ≥3 problemas de calidad

### Ejercicio 4 ✓
- [ ] `03_limpieza_carga.py` crea conexión a PostgreSQL
- [ ] `.env` y `.gitignore` existen
- [ ] Script imprime cuántos registros en cada tabla final
- [ ] Los datos en PostgreSQL se pueden consultar

### Ejercicio 5 ✓
- [ ] `04_analisis.py` lee desde PostgreSQL (pd.read_sql)
- [ ] Calcula 4 métricas solicitadas
- [ ] `dashboard_analisis.pbix` tiene 4 visualizaciones
- [ ] `graficos_docs.md` justifica cada gráfico

### Ejercicio 6 ✓
- [ ] `pipeline.py` tiene 3 funciones: extraer, transformar, cargar
- [ ] Imprime logs en cada paso
- [ ] `pipeline_docs.md` responde las 3 preguntas
- [ ] (Bono) Pipeline corre sobre CSV nuevo sin cambios

### Ejercicio 7 ✓
- [ ] `queries.sql` tiene 4 queries comentadas
- [ ] Query 2 usa CTE
- [ ] Query 3 crea una vista
- [ ] Query 4 usa window functions o subquery
- [ ] `05_sql_pandas.py` ejecuta las 4 con pd.read_sql()

### Ejercicio 8 ✓
- [ ] `dashboard_ejecutivo.pbix` conecta a PostgreSQL
- [ ] Incluye: 1 KPI, 1 línea, 1 comparación, 1 filtro
- [ ] `dashboard_docs.md` justifica decisiones

### Ejercicio 9 ✓
- [ ] PDF de 5 slides con narrativa clara
- [ ] Cada slide tiene título, insight y gráfico/datos
- [ ] `storytelling_docs.md` responde sobre tipo de pregunta

---

## 🎓 Reglas Clave (Hilo Conductor)

1. **Consumo secuencial:** Cada ejercicio consume el output del anterior
   - No puedes leer CSV en Ej 5 (debes leer de PostgreSQL)
   - Punto de consistencia: perderás puntos si rompes la cadena

2. **Documentación obligatoria:** Cada ejercicio (excepto Power BI) tiene un `.md`
   - No justificar = perder puntos

3. **Reproducibilidad:** Alguien debe poder clonar el repo y ejecutar todo
   - Incluye instrucciones de setup en README.md
   - Usa UV para ambiente consistente

4. **Credenciales seguras:** `.env` en `.gitignore`
   - Incluir `.env.example` con estructura

---

## 🚀 Cómo Comenzar Ahora

1. **Clona/descarga el dataset de Kaggle**
2. **Crea `pyproject.toml`** con UV
3. **Diseña el schema.sql** (Ej 1)
4. **Ejecuta `01_python_puro.py`** (Ej 2) — no necesita PostgreSQL
5. **Ejecuta `02_eda.py`** (Ej 3) — verifica calidad
6. **Corre `03_limpieza_carga.py`** (Ej 4) — primer toque a PostgreSQL
7. **Sigue en orden hasta Ej 9**

Cada paso toma ~30-45 minutos si ya dominas la herramienta.

---

## 💡 Consejos Finales

- **Empieza pequeño:** Usa primero 1000 filas para validar el flujo
- **Modulariza:** Funciones reutilizables > código monolítico
- **Documenta mientras haces:** No dejes los `.md` para el final
- **Valida en cada paso:** No avances si no confías en los datos
- **Git commits frecuentes:** Un commit por ejercicio completado

---

**Última actualización:** Abril 2026  
**Duración estimada de lectura de este documento:** 10 minutos  
**Duración estimada del proyecto completo:** 4-5 horas
