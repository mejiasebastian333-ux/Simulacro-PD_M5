# Documentación de Modelado de Datos - RetailCo

## 1. Justificación del Esquema Estrella
Para el proyecto de RetailCo, se seleccionó un **Esquema Estrella (Star Schema)** como arquitectura del Data Warehouse por las siguientes razones:

* **Rendimiento en Consultas (Performance):** Al reducir el número de `JOINs` necesarios en comparación con un esquema copo de nieve, las herramientas de visualización (como Power BI o Tableau) pueden realizar agregaciones mucho más rápido.
* **Simplicidad para el Usuario Final:** Los analistas de negocio pueden entender fácilmente que la tabla de hechos (`fact_sales`) contiene las métricas y las dimensiones contienen los atributos descriptivos.
* **Flexibilidad frente a la Tabla Plana:** A diferencia de una tabla plana (desnormalizada), el esquema estrella evita la redundancia masiva de datos y permite actualizar atributos de dimensiones (como el precio de un producto o la categoría) en un solo lugar sin afectar millones de registros de ventas.

**Comparativa:**
* **vs. Tabla Plana:** La tabla plana ocuparía demasiado almacenamiento y dificultaría la integridad de los datos.
* **vs. Esquema Copo de Nieve:** El "Copo de Nieve" normaliza las dimensiones (ej: separar Categoría de Producto), lo cual añade complejidad técnica y lentitud en las consultas analíticas sin ofrecer un beneficio real para este volumen de datos.

## 2. Diferencias entre OLTP y OLAP
RetailCo opera en un entorno híbrido donde ambas arquitecturas son indispensables:

| Característica | OLTP (Online Transactional Processing) | OLAP (Online Analytical Processing) |
| :--- | :--- | :--- |
| **Propósito** | Soportar las operaciones diarias (ventas en vivo). | Soportar la toma de decisiones y reportes. |
| **Operaciones** | Inserciones, actualizaciones y borrados rápidos. | Consultas complejas de lectura y agregación. |
| **Diseño** | Altamente normalizado (Evita redundancia). | Desnormalizado o Estrella (Optimiza lectura). |
| **Ejemplo** | La base de datos que procesa el pago de un cliente. | Este Data Warehouse que analiza tendencias mensuales. |

**¿Por qué RetailCo necesita ambas?**
RetailCo necesita **OLTP** para que su página web no sea lenta al registrar pedidos, y necesita **OLAP** para que el equipo de liderazgo pueda consultar el historial de 128,000 filas sin bloquear la operación de la tienda online ni afectar la experiencia del cliente.

## 3. Columnas Excluidas del Modelo
Durante el proceso de diseño, se decidió omitir las siguientes columnas del dataset original de Amazon:

* **`promotion-ids`**: Contiene una alta densidad de valores nulos y datos no estructurados (strings largos) que dificultarían el análisis cuantitativo sin un proceso de limpieza de texto avanzado (NLP).
* **`ship-postal-code`**: Para el nivel de análisis requerido por RetailCo (Estado y Ciudad), el código postal aporta una granularidad excesiva que no suma valor estratégico al dashboard ejecutivo.
* **`Unnamed: 22`**: Columna técnica residual del archivo CSV original que no contiene información de negocio.
* **`ASIN`**: Se mantuvo el `SKU` como identificador principal del producto; el ASIN (específico de Amazon) se consideró redundante para un modelo que busca ser agnóstico al canal de venta en el futuro.

---
**Autor:** [Sebastian Mejia]
**Fecha:** 19 de Abril de 2026
**Proyecto:** Prueba de Desempeño Jr - RetailCo