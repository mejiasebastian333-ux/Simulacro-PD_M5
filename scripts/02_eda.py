"""
Ejercicio 3 - EDA con Pandas

Objetivo:
Explorar la estructura y la calidad del dataset base del proyecto
antes de cualquier proceso de limpieza o carga a PostgreSQL.

Este script está escrito con enfoque didáctico:
- organiza el análisis en funciones pequeñas
- imprime resultados útiles para el ejercicio
- deja hallazgos accionables para el ejercicio 4
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = BASE_DIR / "data" / "amazon_sale_report.csv"


def cargar_dataset(ruta_csv: Path) -> pd.DataFrame:
    """
    Carga el dataset con Pandas.

    Usamos low_memory=False para evitar inferencias fragmentadas de tipos
    cuando el archivo es grande y tiene columnas con contenido mezclado.
    """
    if not ruta_csv.exists():
        raise FileNotFoundError(f"No se encontró el dataset en: {ruta_csv}")

    return pd.read_csv(ruta_csv, low_memory=False)


def mostrar_estructura_general(df: pd.DataFrame) -> None:
    """Imprime shape y nombres de columnas para entender el tamaño y alcance."""
    print("=== Estructura general del dataset ===")
    print(f"Filas: {df.shape[0]:,}")
    print(f"Columnas: {df.shape[1]:,}")
    print("\nColumnas disponibles:")
    for columna in df.columns:
        print(f"- {columna}")
    print()


def mostrar_tipos_de_dato(df: pd.DataFrame) -> None:
    """Imprime los dtypes actuales detectados por Pandas."""
    print("=== Tipos de dato por columna ===")
    print(df.dtypes.to_string())
    print()


def analizar_nulos(df: pd.DataFrame) -> pd.Series:
    """
    Calcula el porcentaje de nulos por columna.

    Esta salida ayuda a decidir qué columnas:
    - pueden conservarse
    - necesitan imputación
    - o podrían excluirse del modelo analítico
    """
    nulos_pct = (df.isna().mean() * 100).sort_values(ascending=False)
    print("=== Porcentaje de valores nulos por columna ===")
    print(nulos_pct.to_string())
    print()
    return nulos_pct


def mostrar_estadisticas_descriptivas(df: pd.DataFrame) -> None:
    """
    Imprime estadísticas descriptivas de las columnas numéricas clave.

    Aunque el dataset ya trae algunas columnas como numéricas, aquí dejamos
    claro cuáles son las principales para negocio y calidad del dato.
    """
    columnas_numericas_clave = ["Qty", "Amount", "ship-postal-code"]
    columnas_presentes = [col for col in columnas_numericas_clave if col in df.columns]

    print("=== Estadísticas descriptivas de columnas numéricas clave ===")
    print(df[columnas_presentes].describe().to_string())
    print()


def analizar_duplicados(df: pd.DataFrame) -> dict[str, int]:
    """
    Evalúa duplicados con distintos niveles de granularidad.

    Importante:
    Un mismo 'Order ID' puede repetirse legítimamente si una orden contiene
    varios SKU. Por eso no basta con revisar solo esa columna.
    """
    resultados = {
        "duplicados_fila_completa": int(df.duplicated().sum()),
        "duplicados_order_id": int(df.duplicated(subset=["Order ID"]).sum()),
        "duplicados_order_id_sku": int(df.duplicated(subset=["Order ID", "SKU"]).sum()),
    }

    print("=== Análisis de duplicados ===")
    for nombre, valor in resultados.items():
        print(f"{nombre}: {valor:,}")
    print()
    return resultados


def analizar_valores_invalidos(df: pd.DataFrame) -> dict[str, int]:
    """
    Busca valores potencialmente problemáticos para el análisis.

    Ejemplos:
    - fechas que no convierten bien
    - cantidades en cero o negativas
    - montos negativos o vacíos
    """
    qty = pd.to_numeric(df["Qty"], errors="coerce")
    amount = pd.to_numeric(df["Amount"], errors="coerce")
    fechas = pd.to_datetime(df["Date"], format="%m-%d-%y", errors="coerce")

    resultados = {
        "fechas_no_convertibles": int(fechas.isna().sum()),
        "qty_negativa": int((qty < 0).sum()),
        "qty_cero": int((qty == 0).sum()),
        "amount_negativo": int((amount < 0).sum()),
        "amount_nulo": int(amount.isna().sum()),
    }

    print("=== Valores potencialmente problemáticos ===")
    for nombre, valor in resultados.items():
        print(f"{nombre}: {valor:,}")
    print()
    return resultados


def construir_hallazgos(
    df: pd.DataFrame,
    nulos_pct: pd.Series,
    duplicados: dict[str, int],
    valores_invalidos: dict[str, int],
) -> list[str]:
    """
    Resume los principales problemas de calidad detectados.

    Esta lista sirve como base conceptual para el reporte markdown
    y para diseñar reglas de limpieza en el ejercicio 4.
    """
    hallazgos = [
        (
            "La columna 'Date' está como texto (object) y debe convertirse a "
            "tipo fecha para análisis temporal, agregaciones mensuales y carga "
            "correcta a la dimensión de tiempo."
        ),
        (
            "La columna 'ship-postal-code' está como float64. Esto es riesgoso "
            "porque un código postal es un identificador, no una métrica, y "
            "podría perder ceros a la izquierda."
        ),
        (
            "Las columnas 'fulfilled-by' ({:.2f}%), 'promotion-ids' ({:.2f}%) y "
            "'Unnamed: 22' ({:.2f}%) presentan un nivel alto de nulos. "
            "'Unnamed: 22' además parece una columna residual sin valor analítico."
        ).format(
            nulos_pct.get("fulfilled-by", 0.0),
            nulos_pct.get("promotion-ids", 0.0),
            nulos_pct.get("Unnamed: 22", 0.0),
        ),
        (
            "Existen {:,} registros con 'Qty' igual a cero y {:,} con 'Amount' nulo. "
            "Esto puede distorsionar métricas como revenue, ticket promedio y "
            "eficiencia comercial si no se segmenta correctamente, especialmente "
            "en órdenes canceladas."
        ).format(
            valores_invalidos["qty_cero"],
            valores_invalidos["amount_nulo"],
        ),
        (
            "No hay duplicados exactos de fila completa, pero sí {:,} repeticiones "
            "de 'Order ID'. Esto no implica necesariamente error, porque una orden "
            "puede tener múltiples productos. Aun así, se detectaron {:,} duplicados "
            "exactos en la combinación 'Order ID' + 'SKU', que deben revisarse "
            "durante la limpieza."
        ).format(
            duplicados["duplicados_order_id"],
            duplicados["duplicados_order_id_sku"],
        ),
        (
            "La columna 'Sales Channel ' tiene un espacio final en el nombre. "
            "Es un problema pequeño pero importante porque puede generar errores "
            "silenciosos al seleccionar columnas o construir transformaciones."
        ),
    ]

    print("=== Hallazgos principales del EDA ===")
    for indice, hallazgo in enumerate(hallazgos, start=1):
        print(f"{indice}. {hallazgo}")
    print()
    return hallazgos


def main() -> None:
    """Ejecuta el flujo completo del ejercicio 3."""
    df = cargar_dataset(DATASET_PATH)

    mostrar_estructura_general(df)
    mostrar_tipos_de_dato(df)
    nulos_pct = analizar_nulos(df)
    mostrar_estadisticas_descriptivas(df)
    duplicados = analizar_duplicados(df)
    valores_invalidos = analizar_valores_invalidos(df)
    construir_hallazgos(df, nulos_pct, duplicados, valores_invalidos)


if __name__ == "__main__":
    main()
