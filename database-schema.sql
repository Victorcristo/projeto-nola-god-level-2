-- Adiciona colunas de marca e sub-marca para compatibilidade com o gerador de dados
ALTER TABLE channels ADD COLUMN IF NOT EXISTS brand_id INTEGER REFERENCES brands(id);
ALTER TABLE payment_types ADD COLUMN IF NOT EXISTS brand_id INTEGER REFERENCES brands(id);
ALTER TABLE categories ADD COLUMN IF NOT EXISTS brand_id INTEGER REFERENCES brands(id);
ALTER TABLE products ADD COLUMN IF NOT EXISTS brand_id INTEGER REFERENCES brands(id);
ALTER TABLE items ADD COLUMN IF NOT EXISTS brand_id INTEGER REFERENCES brands(id);
ALTER TABLE option_groups ADD COLUMN IF NOT EXISTS brand_id INTEGER REFERENCES brands(id);
ALTER TABLE stores ADD COLUMN IF NOT EXISTS brand_id INTEGER REFERENCES brands(id);
ALTER TABLE stores ADD COLUMN IF NOT EXISTS sub_brand_id INTEGER REFERENCES sub_brands(id);
-- Tabelas de marca e sub-marca necessárias para o script de geração de dados
CREATE TABLE IF NOT EXISTS brands (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS sub_brands (
    id SERIAL PRIMARY KEY,
    brand_id INTEGER REFERENCES brands(id),
    name VARCHAR(100) NOT NULL
);

-- Tabelas principais para o sistema de vendas de restaurantes

CREATE TABLE IF NOT EXISTS stores (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    city VARCHAR(50),
    state VARCHAR(2),
    is_active BOOLEAN DEFAULT TRUE,
    is_own BOOLEAN DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS channels (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    type CHAR(1) NOT NULL -- 'P' presencial, 'D' delivery
);

CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    customer_name VARCHAR(100),
    email VARCHAR(100),
    phone_number VARCHAR(20),
    birth_date DATE
);

CREATE TABLE IF NOT EXISTS payment_types (
    id SERIAL PRIMARY KEY,
    description VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    brand_id INTEGER,
    name VARCHAR(50) NOT NULL,
    type CHAR(1) NOT NULL -- 'P' produto, 'I' item
);

CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    brand_id INTEGER,
    category_id INTEGER,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS items (
    id SERIAL PRIMARY KEY,
    brand_id INTEGER,
    category_id INTEGER,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS option_groups (
    id SERIAL PRIMARY KEY,
    brand_id INTEGER,
    name VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS sales (
    id SERIAL PRIMARY KEY,
    store_id INTEGER REFERENCES stores(id),
    channel_id INTEGER REFERENCES channels(id),
    customer_id INTEGER REFERENCES customers(id),
    sub_brand_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    customer_name VARCHAR(100),
    sale_status_desc VARCHAR(30),
    total_amount_items NUMERIC(10,2),
    total_discount NUMERIC(10,2),
    total_increase NUMERIC(10,2),
    delivery_fee NUMERIC(10,2),
    service_tax_fee NUMERIC(10,2),
    total_amount NUMERIC(10,2),
    value_paid NUMERIC(10,2),
    production_seconds INTEGER,
    delivery_seconds INTEGER,
    people_quantity INTEGER,
    discount_reason VARCHAR(100),
    origin VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS product_sales (
    id SERIAL PRIMARY KEY,
    sale_id INTEGER REFERENCES sales(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER,
    base_price NUMERIC(10,2),
    total_price NUMERIC(10,2),
    observations VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS item_product_sales (
    id SERIAL PRIMARY KEY,
    product_sale_id INTEGER REFERENCES product_sales(id),
    item_id INTEGER REFERENCES items(id),
    option_group_id INTEGER REFERENCES option_groups(id),
    quantity INTEGER,
    additional_price NUMERIC(10,2),
    price NUMERIC(10,2),
    observations VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS item_item_product_sales (
    id SERIAL PRIMARY KEY,
    item_product_sale_id INTEGER REFERENCES item_product_sales(id),
    item_id INTEGER REFERENCES items(id),
    option_group_id INTEGER REFERENCES option_groups(id),
    quantity INTEGER,
    additional_price NUMERIC(10,2),
    price NUMERIC(10,2)
);

CREATE TABLE IF NOT EXISTS delivery_sales (
    id SERIAL PRIMARY KEY,
    sale_id INTEGER REFERENCES sales(id),
    courier_name VARCHAR(100),
    courier_phone VARCHAR(20),
    courier_type VARCHAR(30),
    delivery_type VARCHAR(30),
    status VARCHAR(30),
    delivery_fee NUMERIC(10,2),
    courier_fee NUMERIC(10,2)
);

CREATE TABLE IF NOT EXISTS delivery_addresses (
    id SERIAL PRIMARY KEY,
    sale_id INTEGER REFERENCES sales(id),
    delivery_sale_id INTEGER REFERENCES delivery_sales(id),
    street VARCHAR(100),
    number VARCHAR(10),
    complement VARCHAR(50),
    neighborhood VARCHAR(50),
    city VARCHAR(50),
    state VARCHAR(2),
    postal_code VARCHAR(10),
    latitude NUMERIC(9,6),
    longitude NUMERIC(9,6)
);

CREATE TABLE IF NOT EXISTS payments (
    id SERIAL PRIMARY KEY,
    sale_id INTEGER REFERENCES sales(id),
    payment_type_id INTEGER REFERENCES payment_types(id),
    value NUMERIC(10,2),
    is_online BOOLEAN DEFAULT FALSE
);
