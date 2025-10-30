-- Exemplo de schema inicial para o banco Nola God Level 2
-- Crie suas tabelas e dados iniciais aqui

CREATE TABLE IF NOT EXISTS restaurants (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sales (
    id SERIAL PRIMARY KEY,
    restaurant_id INTEGER REFERENCES restaurants(id),
    sale_date DATE NOT NULL,
    amount NUMERIC(10,2) NOT NULL
);

-- Adicione mais tabelas conforme necessário
