-- ==============================================================================
-- PROYECTO: RetailCo Data Warehouse
-- ENTREGABLE: Ejercicio 1 - schema.sql
-- DESCRIPCIÓN: Esquema Estrella para el análisis de ventas de E-commerce
-- ==============================================================================

-- 1. Creación de la Base de Datos (Opcional/Manual)
-- CREATE DATABASE retailco_sm;
-- \c retailco_sm;

-- 2. Limpieza (Asegura una ejecución limpia borrando tablas previas)
DROP TABLE IF EXISTS fact_sales CASCADE;
DROP TABLE IF EXISTS dim_product CASCADE;
DROP TABLE IF EXISTS dim_customer CASCADE;
DROP TABLE IF EXISTS dim_shipping CASCADE;
DROP TABLE IF EXISTS dim_time CASCADE;
DROP TABLE IF EXISTS dim_channel CASCADE;

-- 3. Tablas de Dimensiones

-- Dimensión de Productos: Atributos físicos y de categorización
CREATE TABLE dim_product (
    product_id SERIAL PRIMARY KEY,
    sku VARCHAR(100) UNIQUE NOT NULL, -- Código único del producto
    product_name VARCHAR(255),
    category VARCHAR(100),
    size VARCHAR(50),
    design_no VARCHAR(100),
    style VARCHAR(100),
    color VARCHAR(100),
    asin VARCHAR(50),
    weight_kg DECIMAL(10,3)
);

-- Dimensión de Clientes: Segmentación por tipo de negocio y origen
CREATE TABLE dim_customer (
    customer_id SERIAL PRIMARY KEY,
    customer_name VARCHAR(255),
    is_b2b BOOLEAN DEFAULT FALSE, -- Identifica si es venta a empresa
    customer_type VARCHAR(50) -- Nacional o Internacional
);

-- Dimensión de Envío: Seguimiento logístico y estados de la orden
CREATE TABLE dim_shipping (
    shipping_id SERIAL PRIMARY KEY,
    ship_service_level VARCHAR(100), -- Tipo de servicio (Expedited/Standard)
    ship_state VARCHAR(100),
    ship_city VARCHAR(100),
    ship_country VARCHAR(100),
    fulfillment_method VARCHAR(100), -- Gestionado por Amazon o Vendedor
    courier_status VARCHAR(100), -- Estado del transportista
    order_status VARCHAR(100) -- Estado final del pedido
);

-- Dimensión de Tiempo: Atributos para análisis de estacionalidad
CREATE TABLE dim_time (
    time_key INT PRIMARY KEY, -- Llave en formato AAAAMMDD
    full_date DATE NOT NULL,
    day_of_month INT,
    month_number INT,
    quarter INT,
    year_number INT,
    month_name VARCHAR(20),
    week_of_year INT
);

-- Dimensión de Canal: Plataforma de venta y moneda transaccional
CREATE TABLE dim_channel (
    channel_id SERIAL PRIMARY KEY,
    sales_channel VARCHAR(100), -- Ej: Amazon, Myntra
    currency VARCHAR(10)
);

-- 4. Tabla de Hechos (fact_sales)

CREATE TABLE fact_sales (
    sale_id SERIAL PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL, -- ID original de la orden
    
    -- Llaves Foráneas (Relaciones con Dimensiones)
    product_id INT REFERENCES dim_product(product_id),
    customer_id INT REFERENCES dim_customer(customer_id),
    shipping_id INT REFERENCES dim_shipping(shipping_id),
    time_key INT REFERENCES dim_time(time_key),
    channel_id INT REFERENCES dim_channel(channel_id),
    
    -- Métricas cuantitativas (Requerido por el caso de negocio)
    qty INT NOT NULL,
    amount DECIMAL(12,2) NOT NULL, -- Monto neto final
    unit_rate DECIMAL(12,2),
    gross_amount DECIMAL(12,2),
    tp1_cost DECIMAL(12,2), -- Costos de plataforma externa
    tp2_cost DECIMAL(12,2),
    mrp_reference DECIMAL(12,2), -- Precio máximo de venta de referencia
    
    -- Métrica calculada: Ticket Promedio
    -- Se genera automáticamente para asegurar consistencia matemática
    average_ticket DECIMAL(12,2) GENERATED ALWAYS AS (
        CASE WHEN qty > 0 THEN amount / qty ELSE 0 END
    ) STORED
);

-- 5. Índices de Rendimiento
-- Requisito: Al menos un índice sobre la columna de fecha para optimizar reportes
CREATE INDEX idx_fact_sales_time ON fact_sales(time_key);

-- Índices adicionales para mejorar la velocidad de los JOINs en el Dashboard
CREATE INDEX idx_fact_sales_product ON fact_sales(product_id);
CREATE INDEX idx_fact_sales_order ON fact_sales(order_id);