-- Database Schema for Nola God Level 2 Project
-- Created: 2025-10-29

-- Create database (if running outside Docker)
-- CREATE DATABASE nola_db;

-- Use the database
-- \c nola_db;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Stores table
CREATE TABLE IF NOT EXISTS stores (
    id SERIAL PRIMARY KEY,
    store_code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    address TEXT,
    city VARCHAR(50),
    state VARCHAR(20),
    country VARCHAR(50) DEFAULT 'Brazil',
    postal_code VARCHAR(10),
    manager_name VARCHAR(100),
    phone VARCHAR(20),
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sales channels table
CREATE TABLE IF NOT EXISTS sales_channels (
    id SERIAL PRIMARY KEY,
    channel_code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(50) NOT NULL,
    description TEXT,
    commission_rate DECIMAL(5,4) DEFAULT 0.0000,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products table
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    product_code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    category VARCHAR(50),
    brand VARCHAR(50),
    unit_price DECIMAL(10,2) NOT NULL,
    cost_price DECIMAL(10,2),
    barcode VARCHAR(50),
    weight DECIMAL(8,3),
    dimensions VARCHAR(50),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Customers table
CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    customer_code VARCHAR(20) UNIQUE NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    date_of_birth DATE,
    gender VARCHAR(10),
    address TEXT,
    city VARCHAR(50),
    state VARCHAR(20),
    postal_code VARCHAR(10),
    registration_date DATE DEFAULT CURRENT_DATE,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sales table (main transactions table)
CREATE TABLE IF NOT EXISTS sales (
    id SERIAL PRIMARY KEY,
    sale_code VARCHAR(30) UNIQUE NOT NULL,
    store_id INTEGER REFERENCES stores(id),
    channel_id INTEGER REFERENCES sales_channels(id),
    customer_id INTEGER REFERENCES customers(id),
    sale_date DATE NOT NULL,
    sale_time TIME DEFAULT CURRENT_TIME,
    total_amount DECIMAL(12,2) NOT NULL,
    discount_amount DECIMAL(10,2) DEFAULT 0.00,
    tax_amount DECIMAL(10,2) DEFAULT 0.00,
    net_amount DECIMAL(12,2) NOT NULL,
    payment_method VARCHAR(20),
    payment_status VARCHAR(20) DEFAULT 'completed',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sale items table (products sold in each sale)
CREATE TABLE IF NOT EXISTS sale_items (
    id SERIAL PRIMARY KEY,
    sale_id INTEGER REFERENCES sales(id) ON DELETE CASCADE,
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    discount_amount DECIMAL(10,2) DEFAULT 0.00,
    total_amount DECIMAL(12,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sales performance summary table (for analytics)
CREATE TABLE IF NOT EXISTS sales_summary (
    id SERIAL PRIMARY KEY,
    summary_date DATE NOT NULL,
    store_id INTEGER REFERENCES stores(id),
    channel_id INTEGER REFERENCES sales_channels(id),
    total_sales DECIMAL(15,2) DEFAULT 0.00,
    total_transactions INTEGER DEFAULT 0,
    avg_ticket_size DECIMAL(10,2) DEFAULT 0.00,
    top_product_id INTEGER REFERENCES products(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(summary_date, store_id, channel_id)
);

-- Create indexes for better performance
-- Basic indexes for foreign keys and common queries
CREATE INDEX IF NOT EXISTS idx_sales_customer ON sales(customer_id);
CREATE INDEX IF NOT EXISTS idx_sale_items_sale ON sale_items(sale_id);
CREATE INDEX IF NOT EXISTS idx_sale_items_product ON sale_items(product_id);
CREATE INDEX IF NOT EXISTS idx_stores_code ON stores(store_code);
CREATE INDEX IF NOT EXISTS idx_products_code ON products(product_code);
CREATE INDEX IF NOT EXISTS idx_customers_code ON customers(customer_code);
CREATE INDEX IF NOT EXISTS idx_sales_summary_date ON sales_summary(summary_date);

-- Specific analytics indexes (as requested)
CREATE INDEX IF NOT EXISTS sales_date_idx ON sales(sale_date);
CREATE INDEX IF NOT EXISTS sales_channel_idx ON sales(channel_id);
CREATE INDEX IF NOT EXISTS sales_store_idx ON sales(store_id);

-- Note: Additional performance optimizations and materialized views 
-- are available in database/optimizations.sql

-- Create triggers for updated_at timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_stores_updated_at BEFORE UPDATE ON stores
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_sales_channels_updated_at BEFORE UPDATE ON sales_channels
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_customers_updated_at BEFORE UPDATE ON customers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_sales_updated_at BEFORE UPDATE ON sales
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert initial data for sales channels
INSERT INTO sales_channels (channel_code, name, description, commission_rate) VALUES
('ONLINE', 'Online Store', 'E-commerce platform sales', 0.0350),
('RETAIL', 'Retail Store', 'Physical store sales', 0.0000),
('MOBILE', 'Mobile App', 'Mobile application sales', 0.0250),
('PHONE', 'Phone Sales', 'Telephone order sales', 0.0150),
('PARTNER', 'Partner Sales', 'Third-party partner sales', 0.0500)
ON CONFLICT (channel_code) DO NOTHING;

-- Insert sample stores
INSERT INTO stores (store_code, name, address, city, state, manager_name, phone, email) VALUES
('ST001', 'Nola Store Central', 'Rua das Flores, 123', 'São Paulo', 'SP', 'João Silva', '(11) 9999-0001', 'central@nola.com'),
('ST002', 'Nola Store Norte', 'Av. Paulista, 456', 'São Paulo', 'SP', 'Maria Santos', '(11) 9999-0002', 'norte@nola.com'),
('ST003', 'Nola Store Sul', 'Rua Oscar Freire, 789', 'São Paulo', 'SP', 'Pedro Costa', '(11) 9999-0003', 'sul@nola.com'),
('ST004', 'Nola Store RJ', 'Av. Copacabana, 321', 'Rio de Janeiro', 'RJ', 'Ana Lima', '(21) 9999-0004', 'rj@nola.com'),
('ST005', 'Nola Store BH', 'Rua da Bahia, 654', 'Belo Horizonte', 'MG', 'Carlos Oliveira', '(31) 9999-0005', 'bh@nola.com')
ON CONFLICT (store_code) DO NOTHING;

-- Insert sample products
INSERT INTO products (product_code, name, category, brand, unit_price, cost_price) VALUES
('PROD001', 'Smartphone Galaxy X1', 'Electronics', 'Samsung', 1299.99, 950.00),
('PROD002', 'iPhone 15 Pro', 'Electronics', 'Apple', 2299.99, 1800.00),
('PROD003', 'Notebook Dell Inspiron', 'Electronics', 'Dell', 2499.99, 1900.00),
('PROD004', 'Smart TV 55" LG', 'Electronics', 'LG', 1899.99, 1400.00),
('PROD005', 'Headphone Sony WH-1000XM4', 'Electronics', 'Sony', 899.99, 650.00),
('PROD006', 'Camisa Polo Masculina', 'Clothing', 'Lacoste', 299.99, 150.00),
('PROD007', 'Tênis Nike Air Max', 'Footwear', 'Nike', 499.99, 300.00),
('PROD008', 'Perfume Chanel N°5', 'Beauty', 'Chanel', 899.99, 500.00),
('PROD009', 'Relógio Rolex Submariner', 'Accessories', 'Rolex', 45999.99, 35000.00),
('PROD010', 'Cafeteira Nespresso', 'Home', 'Nespresso', 699.99, 450.00)
ON CONFLICT (product_code) DO NOTHING;

-- Comments
COMMENT ON TABLE stores IS 'Physical and virtual stores information';
COMMENT ON TABLE sales_channels IS 'Different sales channels (online, retail, mobile, etc.)';
COMMENT ON TABLE products IS 'Product catalog';
COMMENT ON TABLE customers IS 'Customer information';
COMMENT ON TABLE sales IS 'Main sales transactions';
COMMENT ON TABLE sale_items IS 'Individual items sold in each transaction';
COMMENT ON TABLE sales_summary IS 'Daily sales summary for analytics and reporting';