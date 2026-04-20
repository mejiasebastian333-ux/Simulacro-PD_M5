"""
Ejercicio 4 - Limpieza, transformación y carga a PostgreSQL

Objetivo:
Tomar el dataset base del proyecto, aplicar reglas de limpieza justificadas
y cargar el resultado al esquema estrella definido en `schema.sql`.

Enfoque de implementación:
- Pandas para lectura y transformación
- psycopg2 para conexión a PostgreSQL
- COPY para cargas masivas eficientes

El script está comentado con intención didáctica para que se entienda
qué se hace, cómo se hace y por qué se tomó cada decisión.
"""

from __future__ import annotations

from io import StringIO
from pathlib import Path
import os

import pandas as pd
import psycopg2
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = BASE_DIR / "data" / "amazon_sale_report.csv"
SCHEMA_PATH = BASE_DIR / "schema.sql"
ENV_PATH = BASE_DIR / ".env"


def cargar_dataset(ruta_csv: Path) -> pd.DataFrame:
    """
    Carga el CSV principal del proyecto.

    `low_memory=False` evita inferencias inconsistentes de tipos
    cuando el archivo es grande.
    """
    if not ruta_csv.exists():
        raise FileNotFoundError(f"No se encontró el dataset en: {ruta_csv}")

    return pd.read_csv(ruta_csv, low_memory=False)


def normalizar_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normaliza encabezados para que el código sea más robusto.

    Reglas:
    - quitar espacios laterales
    - convertir a minúscula
    - reemplazar espacios y guiones por guion bajo

    Esto evita errores silenciosos como el de `Sales Channel ` que en origen
    trae un espacio final.
    """
    df = df.copy()
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )
    return df


def eliminar_columnas_no_utiles(df: pd.DataFrame) -> pd.DataFrame:
    """
    Elimina columnas que no forman parte del modelo estrella final.

    Decisiones basadas en ejercicios 1 y 3:
    - `unnamed_22`: columna residual sin valor analítico
    - `promotion_ids`: alto nivel de nulos y texto poco estructurado
    - `ship_postal_code`: se excluyó del modelo por granularidad excesiva
    - `index`: es un índice técnico del archivo fuente, no una variable de negocio
    """
    df = df.copy()
    columnas_a_eliminar = ["unnamed_22", "promotion_ids", "ship_postal_code", "index"]
    columnas_presentes = [col for col in columnas_a_eliminar if col in df.columns]
    return df.drop(columns=columnas_presentes)


def eliminar_duplicados(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Elimina duplicados con una granularidad coherente con el negocio.

    No usamos solo `order_id`, porque una orden puede incluir varios SKU.
    Usamos una llave compuesta más razonable para una línea de pedido.
    """
    df = df.copy()
    criterio = ["order_id", "sku", "date", "status"]
    antes = len(df)
    df = df.drop_duplicates(subset=criterio, keep="first")
    eliminados = antes - len(df)
    return df, eliminados


def tratar_nulos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Trata valores nulos con criterio analítico y técnico.

    Reglas elegidas:
    - Variables geográficas y logísticas: se completa con `unknown`
      para conservar el registro y evitar perder contexto operacional.
    - `currency`: se completa con `unknown` para no bloquear la dimensión canal.
    - `amount`: se rellena con 0 cuando falta. Esto es útil porque:
      1. la fact table exige NOT NULL
      2. muchos casos están ligados a órdenes canceladas
      3. preserva el registro sin inflar revenue
    - `fulfilled_by`: se completa con `unknown` porque sí aporta contexto
      logístico, pero viene muy incompleta.
    """
    df = df.copy()

    columnas_texto_unknown = [
        "ship_city",
        "ship_state",
        "ship_country",
        "courier_status",
        "fulfilled_by",
        "currency",
    ]

    for columna in columnas_texto_unknown:
        if columna in df.columns:
            df[columna] = df[columna].fillna("unknown").astype(str).str.strip()

    if "amount" in df.columns:
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)

    if "qty" in df.columns:
        df["qty"] = pd.to_numeric(df["qty"], errors="coerce").fillna(0).astype(int)

    if "b2b" in df.columns:
        # Aseguramos que quede como booleano real para cargar bien a PostgreSQL.
        df["b2b"] = df["b2b"].fillna(False).astype(bool)

    return df


def transformar_tipos_y_fechas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convierte columnas al tipo correcto y elimina filas imposibles de fechar.

    Si una fecha no convierte, la fila no puede alimentar `dim_time`,
    por lo que se elimina del proceso.
    """
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], format="%m-%d-%y", errors="coerce")
    df = df.dropna(subset=["date"])
    return df


def crear_columnas_derivadas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Genera columnas derivadas para tiempo, cliente y métricas.

    Columnas importantes:
    - `time_key` para relacionar con dim_time
    - `customer_type` para segmentar nacional vs internacional
    - `customer_name` como etiqueta derivada mínima
    - `ticket_promedio` para análisis y validaciones
    """
    df = df.copy()

    df["time_key"] = df["date"].dt.strftime("%Y%m%d").astype(int)
    df["day_of_month"] = df["date"].dt.day.astype(int)
    df["month_number"] = df["date"].dt.month.astype(int)
    df["quarter"] = df["date"].dt.quarter.astype(int)
    df["year_number"] = df["date"].dt.year.astype(int)
    df["month_name"] = df["date"].dt.month_name()
    df["week_of_year"] = df["date"].dt.isocalendar().week.astype(int)

    df["customer_type"] = df["ship_country"].apply(
        lambda country: "nacional" if str(country).strip().upper() == "IN" else "internacional"
    )
    df["customer_name"] = df["b2b"].map(
        {True: "cliente_b2b_no_identificado", False: "cliente_b2c_no_identificado"}
    )

    # El dataset no trae un nombre de producto explícito, así que usamos `style`
    # como descripción mínima reutilizable del ítem.
    df["product_name"] = df["style"].fillna("unknown").astype(str).str.strip()
    df["design_no"] = df["style"].fillna("unknown").astype(str).str.strip()
    df["color"] = None
    df["weight_kg"] = None

    # `unit_rate` y `gross_amount` no llegan listos en el archivo fuente.
    # Se derivan de la información disponible sin inventar ingresos.
    df["unit_rate"] = df.apply(
        lambda row: round(row["amount"] / row["qty"], 2) if row["qty"] > 0 else 0.0,
        axis=1,
    )
    df["gross_amount"] = df["amount"]
    df["ticket_promedio"] = df["unit_rate"]

    # No hay columnas confiables en el CSV para estas métricas del modelo.
    df["tp1_cost"] = None
    df["tp2_cost"] = None
    df["mrp_reference"] = None

    return df


def preparar_dimensiones(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """
    Construye DataFrames únicos para cada dimensión del esquema estrella.
    """
    dim_product = (
        df[
            [
                "sku",
                "product_name",
                "category",
                "size",
                "design_no",
                "style",
                "color",
                "asin",
                "weight_kg",
            ]
        ]
        .drop_duplicates(subset=["sku"], keep="first")
        .reset_index(drop=True)
    )

    dim_customer = (
        df[["customer_name", "b2b", "customer_type"]]
        .drop_duplicates()
        .rename(columns={"b2b": "is_b2b"})
        .reset_index(drop=True)
    )

    dim_shipping = (
        df[
            [
                "ship_service_level",
                "ship_state",
                "ship_city",
                "ship_country",
                "fulfilment",
                "courier_status",
                "status",
            ]
        ]
        .drop_duplicates()
        .rename(
            columns={
                "fulfilment": "fulfillment_method",
                "status": "order_status",
            }
        )
        .reset_index(drop=True)
    )

    dim_time = (
        df[
            [
                "time_key",
                "date",
                "day_of_month",
                "month_number",
                "quarter",
                "year_number",
                "month_name",
                "week_of_year",
            ]
        ]
        .drop_duplicates()
        .rename(columns={"date": "full_date"})
        .drop_duplicates(subset=["time_key"], keep="first")
        .sort_values("full_date")
        .reset_index(drop=True)
    )

    dim_channel = (
        df[["sales_channel", "currency"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )

    return {
        "dim_product": dim_product,
        "dim_customer": dim_customer,
        "dim_shipping": dim_shipping,
        "dim_time": dim_time,
        "dim_channel": dim_channel,
    }


def cargar_configuracion() -> dict[str, str]:
    """
    Carga credenciales desde `.env`.

    Mantener credenciales fuera del código es una buena práctica básica
    de seguridad y reproducibilidad.
    """
    load_dotenv(ENV_PATH)

    config = {
        "host": os.getenv("DB_HOST"),
        "port": os.getenv("DB_PORT"),
        "dbname": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
    }

    faltantes = [clave for clave, valor in config.items() if not valor]
    if faltantes:
        raise ValueError(
            "Faltan variables obligatorias en .env: " + ", ".join(faltantes)
        )

    return config


def crear_conexion(config: dict[str, str]) -> psycopg2.extensions.connection:
    """Abre la conexión a PostgreSQL usando psycopg2."""
    return psycopg2.connect(**config)


def ejecutar_schema(conn: psycopg2.extensions.connection, ruta_schema: Path) -> None:
    """
    Ejecuta `schema.sql` para reconstruir el modelo desde cero.

    Esto hace que el proceso sea reproducible y no dependa de correr pasos
    manuales en DBeaver cada vez.
    """
    if not ruta_schema.exists():
        raise FileNotFoundError(f"No se encontró schema.sql en: {ruta_schema}")

    sql_script = ruta_schema.read_text(encoding="utf-8")
    with conn.cursor() as cur:
        cur.execute(sql_script)
    conn.commit()


def copy_dataframe(
    conn: psycopg2.extensions.connection,
    df: pd.DataFrame,
    table_name: str,
    columns: list[str],
) -> None:
    """
    Carga un DataFrame a PostgreSQL usando COPY desde memoria.

    `COPY` es más eficiente que insertar fila a fila y encaja muy bien
    para este ejercicio, que es una carga masiva inicial.
    """
    if df.empty:
        return

    buffer = StringIO()
    df_to_copy = df[columns].copy()
    df_to_copy = df_to_copy.where(pd.notna(df_to_copy), None)
    df_to_copy.to_csv(buffer, index=False, header=False)
    buffer.seek(0)

    columnas_sql = ", ".join(columns)
    copy_sql = (
        f"COPY {table_name} ({columnas_sql}) "
        "FROM STDIN WITH (FORMAT CSV)"
    )

    with conn.cursor() as cur:
        cur.copy_expert(copy_sql, buffer)
    conn.commit()


def obtener_dimension(
    conn: psycopg2.extensions.connection,
    query: str,
) -> pd.DataFrame:
    """Lee una dimensión ya cargada para poder resolver llaves sustitutas."""
    return pd.read_sql_query(query, conn)


def construir_fact_sales(
    df_limpio: pd.DataFrame,
    conn: psycopg2.extensions.connection,
) -> pd.DataFrame:
    """
    Construye la fact table resolviendo claves de cada dimensión.

    Estrategia:
    - leer dimensiones ya cargadas
    - hacer merges con el DataFrame limpio
    - seleccionar solo columnas necesarias para fact_sales
    """
    dim_product = obtener_dimension(
        conn,
        """
        SELECT product_id, sku
        FROM dim_product
        """,
    )
    dim_customer = obtener_dimension(
        conn,
        """
        SELECT customer_id, customer_name, is_b2b, customer_type
        FROM dim_customer
        """,
    )
    dim_shipping = obtener_dimension(
        conn,
        """
        SELECT shipping_id, ship_service_level, ship_state, ship_city, ship_country,
               fulfillment_method, courier_status, order_status
        FROM dim_shipping
        """,
    )
    dim_channel = obtener_dimension(
        conn,
        """
        SELECT channel_id, sales_channel, currency
        FROM dim_channel
        """,
    )

    fact = df_limpio.merge(dim_product, on="sku", how="left")
    fact = fact.merge(
        dim_customer,
        left_on=["customer_name", "b2b", "customer_type"],
        right_on=["customer_name", "is_b2b", "customer_type"],
        how="left",
    )
    fact = fact.merge(
        dim_shipping,
        left_on=[
            "ship_service_level",
            "ship_state",
            "ship_city",
            "ship_country",
            "fulfilment",
            "courier_status",
            "status",
        ],
        right_on=[
            "ship_service_level",
            "ship_state",
            "ship_city",
            "ship_country",
            "fulfillment_method",
            "courier_status",
            "order_status",
        ],
        how="left",
    )
    fact = fact.merge(dim_channel, on=["sales_channel", "currency"], how="left")

    columnas_fk = ["product_id", "customer_id", "shipping_id", "channel_id"]
    if fact[columnas_fk].isna().any().any():
        raise ValueError(
            "No se pudieron resolver todas las llaves foráneas para fact_sales."
        )

    fact_sales = fact[
        [
            "order_id",
            "product_id",
            "customer_id",
            "shipping_id",
            "time_key",
            "channel_id",
            "qty",
            "amount",
            "unit_rate",
            "gross_amount",
            "tp1_cost",
            "tp2_cost",
            "mrp_reference",
        ]
    ].copy()

    # Las claves sustitutas deben ir como enteros reales para PostgreSQL.
    columnas_enteras = ["product_id", "customer_id", "shipping_id", "time_key", "channel_id", "qty"]
    for columna in columnas_enteras:
        fact_sales[columna] = fact_sales[columna].astype(int)

    return fact_sales


def contar_registros(conn: psycopg2.extensions.connection, tabla: str) -> int:
    """Cuenta cuántos registros quedaron en una tabla dada."""
    with conn.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) FROM {tabla}")
        return int(cur.fetchone()[0])


def mostrar_resumen_final(
    filas_iniciales: int,
    filas_finales: int,
    duplicados_eliminados: int,
    conteos_tablas: dict[str, int],
) -> None:
    """Imprime un resumen ejecutivo de la ejecución del ETL."""
    print("=== Resumen final de la carga ===")
    print(f"Registros iniciales en el CSV: {filas_iniciales:,}")
    print(f"Registros después de limpieza: {filas_finales:,}")
    print(f"Duplicados eliminados: {duplicados_eliminados:,}")

    print("\nRegistros cargados por tabla:")
    for tabla, cantidad in conteos_tablas.items():
        print(f"- {tabla}: {cantidad:,}")


def main() -> None:
    """
    Ejecuta el flujo completo del ejercicio 4.

    Orden:
    1. Leer dataset
    2. Normalizar y limpiar
    3. Derivar columnas útiles
    4. Reconstruir el esquema
    5. Cargar dimensiones
    6. Construir y cargar fact_sales
    7. Imprimir conteos finales
    """
    config = cargar_configuracion()

    df = cargar_dataset(DATASET_PATH)
    filas_iniciales = len(df)

    df = normalizar_columnas(df)
    df = eliminar_columnas_no_utiles(df)
    df, duplicados_eliminados = eliminar_duplicados(df)
    df = tratar_nulos(df)
    df = transformar_tipos_y_fechas(df)
    df = crear_columnas_derivadas(df)
    filas_finales = len(df)

    dimensiones = preparar_dimensiones(df)

    with crear_conexion(config) as conn:
        ejecutar_schema(conn, SCHEMA_PATH)

        copy_dataframe(
            conn,
            dimensiones["dim_product"],
            "dim_product",
            [
                "sku",
                "product_name",
                "category",
                "size",
                "design_no",
                "style",
                "color",
                "asin",
                "weight_kg",
            ],
        )
        copy_dataframe(
            conn,
            dimensiones["dim_customer"],
            "dim_customer",
            ["customer_name", "is_b2b", "customer_type"],
        )
        copy_dataframe(
            conn,
            dimensiones["dim_shipping"],
            "dim_shipping",
            [
                "ship_service_level",
                "ship_state",
                "ship_city",
                "ship_country",
                "fulfillment_method",
                "courier_status",
                "order_status",
            ],
        )
        copy_dataframe(
            conn,
            dimensiones["dim_time"],
            "dim_time",
            [
                "time_key",
                "full_date",
                "day_of_month",
                "month_number",
                "quarter",
                "year_number",
                "month_name",
                "week_of_year",
            ],
        )
        copy_dataframe(
            conn,
            dimensiones["dim_channel"],
            "dim_channel",
            ["sales_channel", "currency"],
        )

        fact_sales = construir_fact_sales(df, conn)
        copy_dataframe(
            conn,
            fact_sales,
            "fact_sales",
            [
                "order_id",
                "product_id",
                "customer_id",
                "shipping_id",
                "time_key",
                "channel_id",
                "qty",
                "amount",
                "unit_rate",
                "gross_amount",
                "tp1_cost",
                "tp2_cost",
                "mrp_reference",
            ],
        )

        conteos_tablas = {
            "dim_product": contar_registros(conn, "dim_product"),
            "dim_customer": contar_registros(conn, "dim_customer"),
            "dim_shipping": contar_registros(conn, "dim_shipping"),
            "dim_time": contar_registros(conn, "dim_time"),
            "dim_channel": contar_registros(conn, "dim_channel"),
            "fact_sales": contar_registros(conn, "fact_sales"),
        }

    mostrar_resumen_final(
        filas_iniciales=filas_iniciales,
        filas_finales=filas_finales,
        duplicados_eliminados=duplicados_eliminados,
        conteos_tablas=conteos_tablas,
    )


if __name__ == "__main__":
    main()
