"""
Ejercicio 5 - Analisis con Pandas y PostgreSQL

Objetivo:
Leer el esquema estrella ya cargado en PostgreSQL y responder
preguntas de negocio directamente desde la base, no desde el CSV.

Decision analitica clave:
- Para los KPI comerciales principales se excluyen las ordenes canceladas.
- Las ordenes canceladas siguen existiendo en el DWH, pero no se usan
  para medir revenue efectivo.
"""

from __future__ import annotations

from pathlib import Path
import os

import pandas as pd
import psycopg2
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = BASE_DIR / ".env"


def cargar_configuracion() -> dict[str, str]:
    """Carga credenciales desde el archivo `.env`."""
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
    """Abre la conexion a PostgreSQL."""
    return psycopg2.connect(**config)


def leer_consulta(
    conn: psycopg2.extensions.connection,
    query: str,
) -> pd.DataFrame:
    """Ejecuta una consulta SQL y retorna un DataFrame."""
    return pd.read_sql_query(query, conn)


def consultar_top_sku_revenue(conn: psycopg2.extensions.connection) -> pd.DataFrame:
    """
    Top 10 SKU por revenue efectivo.

    Se excluyen estados cancelados porque el objetivo es medir ventas
    comercialmente realizadas.
    """
    query = """
    SELECT
        dp.sku,
        dp.product_name,
        ROUND(SUM(fs.amount)::numeric, 2) AS total_revenue
    FROM fact_sales fs
    JOIN dim_product dp
        ON fs.product_id = dp.product_id
    JOIN dim_shipping ds
        ON fs.shipping_id = ds.shipping_id
    WHERE ds.order_status <> 'Cancelled'
    GROUP BY dp.sku, dp.product_name
    ORDER BY total_revenue DESC
    LIMIT 10;
    """
    return leer_consulta(conn, query)


def consultar_ventas_por_mes(conn: psycopg2.extensions.connection) -> pd.DataFrame:
    """
    Ventas totales por mes.

    Se construye una llave de mes ordenable para que el resultado sea
    facil de usar luego en Power BI o en tablas de control.
    """
    query = """
    SELECT
        DATE_TRUNC('month', dt.full_date)::date AS mes,
        ROUND(SUM(fs.amount)::numeric, 2) AS total_ventas
    FROM fact_sales fs
    JOIN dim_time dt
        ON fs.time_key = dt.time_key
    JOIN dim_shipping ds
        ON fs.shipping_id = ds.shipping_id
    WHERE ds.order_status <> 'Cancelled'
    GROUP BY DATE_TRUNC('month', dt.full_date)
    ORDER BY mes;
    """
    return leer_consulta(conn, query)


def consultar_ticket_promedio_categoria(
    conn: psycopg2.extensions.connection,
) -> pd.DataFrame:
    """
    Ticket promedio por categoria.

    Se calcula como SUM(amount) / SUM(qty), que es una forma agregada
    mas consistente que promediar tickets fila a fila.
    """
    query = """
    SELECT
        dp.category,
        ROUND(
            (SUM(fs.amount) / NULLIF(SUM(fs.qty), 0))::numeric,
            2
        ) AS ticket_promedio
    FROM fact_sales fs
    JOIN dim_product dp
        ON fs.product_id = dp.product_id
    JOIN dim_shipping ds
        ON fs.shipping_id = ds.shipping_id
    WHERE ds.order_status <> 'Cancelled'
    GROUP BY dp.category
    ORDER BY ticket_promedio DESC NULLS LAST;
    """
    return leer_consulta(conn, query)


def consultar_revenue_por_canal(conn: psycopg2.extensions.connection) -> pd.DataFrame:
    """Revenue efectivo agregado por canal de venta."""
    query = """
    SELECT
        dc.sales_channel,
        ROUND(SUM(fs.amount)::numeric, 2) AS total_revenue
    FROM fact_sales fs
    JOIN dim_channel dc
        ON fs.channel_id = dc.channel_id
    JOIN dim_shipping ds
        ON fs.shipping_id = ds.shipping_id
    WHERE ds.order_status <> 'Cancelled'
    GROUP BY dc.sales_channel
    ORDER BY total_revenue DESC;
    """
    return leer_consulta(conn, query)


def imprimir_resultado(titulo: str, df: pd.DataFrame) -> None:
    """Imprime cada resultado con un titulo legible."""
    print(f"=== {titulo} ===")
    print(df.to_string(index=False))
    print()


def main() -> None:
    """
    Ejecuta el analisis del ejercicio 5.

    El flujo se apoya totalmente en PostgreSQL como fuente oficial.
    """
    config = cargar_configuracion()

    with crear_conexion(config) as conn:
        top_sku = consultar_top_sku_revenue(conn)
        ventas_mes = consultar_ventas_por_mes(conn)
        ticket_categoria = consultar_ticket_promedio_categoria(conn)
        revenue_canal = consultar_revenue_por_canal(conn)

    imprimir_resultado("Top 10 SKU por revenue total", top_sku)
    imprimir_resultado("Ventas totales por mes", ventas_mes)
    imprimir_resultado("Ticket promedio por categoria", ticket_categoria)
    imprimir_resultado("Revenue por canal de venta", revenue_canal)


if __name__ == "__main__":
    main()
