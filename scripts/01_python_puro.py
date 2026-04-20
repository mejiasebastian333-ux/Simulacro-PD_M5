"""
Ejercicio 2 - Python puro

Objetivo:
Leer el dataset CSV sin usar Pandas, validar datos numéricos,
calcular métricas básicas y exportar un archivo reducido.

Este script está escrito de forma intencionalmente didáctica:
- usa solo librerías estándar de Python
- separa cada responsabilidad en funciones pequeñas
- explica con comentarios el "qué", el "cómo" y el "por qué"
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path


# Rutas principales del ejercicio.
# Se usan rutas relativas al proyecto para que el script sea reproducible
# en cualquier máquina donde se clone el repositorio.
BASE_DIR = Path(__file__).resolve().parents[1]
INPUT_CSV = BASE_DIR / "data" / "amazon_sale_report.csv"
OUTPUT_CSV = BASE_DIR / "outputs" / "ordenes_filtradas.csv"


def leer_csv(ruta_csv: Path) -> list[dict[str, str]]:
    """
    Lee el archivo CSV usando solo el módulo csv de Python.

    ¿Por qué usamos csv.DictReader?
    Porque convierte cada fila en un diccionario donde la llave es el nombre
    de la columna. Esto hace el código más legible que trabajar por índices
    numéricos como fila[0], fila[1], etc.

    ¿Qué retorna?
    Una lista de diccionarios, que es exactamente lo pedido por el ejercicio.
    """
    if not ruta_csv.exists():
        raise FileNotFoundError(f"No se encontró el archivo fuente: {ruta_csv}")

    # newline="" evita problemas de salto de línea al leer CSVs,
    # especialmente entre distintos sistemas operativos.
    with ruta_csv.open(mode="r", encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        return list(lector)


def validar_columnas_requeridas(
    registros: list[dict[str, str]], columnas_requeridas: list[str]
) -> None:
    """
    Verifica que el CSV contenga las columnas mínimas necesarias.

    Esto es importante porque todo el ejercicio depende de estas columnas:
    - Order ID: identificador de la orden
    - SKU: identificador del producto
    - Amount: monto monetario
    - Qty: cantidad vendida
    """
    if not registros:
        raise ValueError("El CSV está vacío o no contiene filas de datos.")

    columnas_presentes = set(registros[0].keys())
    faltantes = [columna for columna in columnas_requeridas if columna not in columnas_presentes]

    if faltantes:
        raise ValueError(
            "Faltan columnas obligatorias en el CSV: " + ", ".join(faltantes)
        )


def convertir_float_seguro(valor: str) -> float:
    """
    Convierte un texto a float.

    ¿Por qué existe esta función?
    Porque los CSV suelen traer valores vacíos, espacios o texto no numérico.
    Centralizar la conversión evita repetir lógica y hace más claro el manejo
    de errores.
    """
    texto = (valor or "").strip()
    return float(texto)


def convertir_int_seguro(valor: str) -> int:
    """
    Convierte un texto a entero.

    En algunos datasets la cantidad puede venir como "1", "2" o incluso "1.0".
    Por eso primero pasamos por float y luego por int.
    """
    texto = (valor or "").strip()
    return int(float(texto))


def calcular_total_ventas(registros: list[dict[str, str]]) -> tuple[float, int]:
    """
    Calcula el total de ventas usando comprensión de listas.

    Requisito del ejercicio:
    Se pide explícitamente usar list comprehension y manejar errores de
    conversión con try/except.

    Estrategia:
    - Recorremos cada fila.
    - Intentamos convertir Amount.
    - Si falla, contamos ese registro como inválido.
    - Si funciona, guardamos el monto en una lista.
    - Al final sumamos solo los montos válidos.
    """
    montos_validos: list[float] = []
    registros_con_error = 0

    for fila in registros:
        try:
            monto = convertir_float_seguro(fila["Amount"])
            montos_validos.append(monto)
        except (ValueError, TypeError):
            registros_con_error += 1

    # Aquí sí se cumple el requerimiento de usar comprensión de listas
    # para construir la colección que luego será sumada.
    total_ventas = sum([monto for monto in montos_validos])
    return total_ventas, registros_con_error


def top_skus_por_cantidad(
    registros: list[dict[str, str]], limite: int = 5
) -> tuple[list[tuple[str, int]], int]:
    """
    Obtiene los SKU con mayor cantidad vendida.

    ¿Cómo lo hacemos?
    - Acumulamos la cantidad total por SKU en un diccionario.
    - Luego ordenamos de mayor a menor.

    ¿Por qué este enfoque es eficiente?
    Porque hacemos una sola pasada principal sobre los registros para acumular
    cantidades. Eso evita usar bucles innecesarios y cumple el criterio del
    ejercicio.

    Retorna:
    - lista de tuplas (sku, qty_total)
    - cantidad de filas cuyo Qty no pudo convertirse a número
    """
    cantidad_por_sku: defaultdict[str, int] = defaultdict(int)
    registros_con_error = 0

    for fila in registros:
        sku = (fila.get("SKU") or "").strip()

        # Si no hay SKU, no podemos agrupar ese producto correctamente,
        # así que se omite del ranking.
        if not sku:
            continue

        try:
            qty = convertir_int_seguro(fila["Qty"])
            cantidad_por_sku[sku] += qty
        except (ValueError, TypeError):
            registros_con_error += 1

    top_skus = sorted(
        cantidad_por_sku.items(),
        key=lambda item: item[1],
        reverse=True,
    )[:limite]

    return top_skus, registros_con_error


def exportar_ordenes_filtradas(
    registros: list[dict[str, str]],
    ruta_salida: Path,
    columnas: list[str],
) -> None:
    """
    Exporta un nuevo CSV con solo las columnas pedidas por el ejercicio.

    ¿Por qué generar este archivo?
    Porque deja evidencia tangible del procesamiento realizado y produce uno
    de los entregables requeridos: 'ordenes_filtradas.csv'.
    """
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)

    with ruta_salida.open(mode="w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas)
        escritor.writeheader()

        for fila in registros:
            fila_filtrada = {columna: fila.get(columna, "") for columna in columnas}
            escritor.writerow(fila_filtrada)


def main() -> None:
    """
    Orquesta el flujo completo del ejercicio 2.

    Orden lógico:
    1. Leer el archivo fuente.
    2. Validar estructura mínima.
    3. Calcular total de ventas.
    4. Identificar top 5 SKU por cantidad.
    5. Exportar archivo reducido.
    6. Mostrar resultados de forma clara en consola.
    """
    columnas_requeridas = ["Order ID", "SKU", "Amount", "Qty"]

    registros = leer_csv(INPUT_CSV)
    validar_columnas_requeridas(registros, columnas_requeridas)


    total_ventas, errores_amount = calcular_total_ventas(registros)
    top_5_skus, errores_qty = top_skus_por_cantidad(registros, limite=5)

    exportar_ordenes_filtradas(registros, OUTPUT_CSV, columnas_requeridas)

    print("=== Ejercicio 2: Python puro ===")
    print(f"Archivo fuente: {INPUT_CSV}")
    print(f"Total de registros leídos: {len(registros):,}")
    print(f"Total de ventas válidas (Amount): {total_ventas:,.2f}")
    print(f"Registros con error al convertir Amount: {errores_amount:,}")
    print(f"Registros con error al convertir Qty: {errores_qty:,}")
    print("Top 5 SKU por cantidad vendida:")

    for posicion, (sku, qty_total) in enumerate(top_5_skus, start=1):
        print(f"{posicion}. {sku}: {qty_total:,} unidades")

    print(f"Archivo exportado: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
