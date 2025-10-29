# Endpoint Analytics - Top Products

## 📊 Endpoint `/api/v1/analytics/top-products`

### Descrição
Retorna os produtos com melhor performance baseado na receita total, com métricas detalhadas de vendas.

### Parâmetros Query

| Parâmetro | Tipo | Obrigatório | Descrição | Exemplo |
|-----------|------|-------------|-----------|---------|
| `start_date` | date | Não | Data início análise (YYYY-MM-DD) | `2025-10-01` |
| `end_date` | date | Não | Data fim análise (YYYY-MM-DD) | `2025-10-29` |
| `channel` | string | Não | Filtro por canal de venda | `ONLINE` |
| `store_id` | integer | Não | Filtro por ID da loja | `1` |
| `limit` | integer | Não | Número máximo de produtos (1-100) | `10` |

### Resposta

```json
{
  "data": [
    {
      "product_id": 1,
      "product_code": "PROD000001",
      "product_name": "Samsung Smartphone Galaxy X1",
      "category": "Electronics",
      "brand": "Samsung",
      "total_orders": 150,
      "total_quantity": 175,
      "total_revenue": 227499.75,
      "avg_price": 1299.99,
      "avg_order_quantity": 1.17
    }
  ],
  "filters": {
    "start_date": "2025-09-29",
    "end_date": "2025-10-29",
    "channel": null,
    "store_id": null,
    "limit": 10
  },
  "total_products_analyzed": 250,
  "analysis_period": "2025-09-29 to 2025-10-29"
}
```

## 🧪 Exemplos de Uso

### 1. Top 10 produtos (últimos 30 dias)
```bash
curl "http://localhost:8000/api/v1/analytics/top-products"
```

### 2. Top 5 produtos de uma loja específica
```bash
curl "http://localhost:8000/api/v1/analytics/top-products?store_id=1&limit=5"
```

### 3. Top produtos do canal online no último mês
```bash
curl "http://localhost:8000/api/v1/analytics/top-products?channel=ONLINE&start_date=2025-10-01&end_date=2025-10-29"
```

### 4. Top produtos de período específico
```bash
curl "http://localhost:8000/api/v1/analytics/top-products?start_date=2025-09-01&end_date=2025-09-30&limit=20"
```

## 📈 Outros Endpoints Analytics

### `/api/v1/analytics/top-products/by-category`
Retorna top produtos agrupados por categoria.

```bash
curl "http://localhost:8000/api/v1/analytics/top-products/by-category?limit_per_category=3"
```

### `/api/v1/analytics/products/performance-trends`
Retorna tendências de performance de produtos específicos ao longo do tempo.

```bash
curl "http://localhost:8000/api/v1/analytics/products/performance-trends?product_ids=1,2,3&group_by=week"
```

## 🔍 Query SQL Otimizada

O endpoint utiliza uma query SQL otimizada com:

- **JOIN** otimizado entre `sale_items`, `sales`, `products`, `sales_channels` e `stores`
- **GROUP BY** por produto para agregação
- **ORDER BY** total_revenue DESC para ranking
- **Índices** utilizados: `idx_sales_date`, `idx_sale_items_product`, `idx_sales_store`, `idx_sales_channel`
- **Filtros** parameterizados para evitar SQL injection

```sql
SELECT 
    p.id as product_id,
    p.product_code,
    p.name as product_name,
    p.category,
    p.brand,
    COUNT(DISTINCT s.id) as total_orders,
    SUM(si.quantity) as total_quantity,
    SUM(si.total_amount) as total_revenue,
    AVG(si.unit_price) as avg_price,
    AVG(si.quantity::decimal) as avg_order_quantity
FROM sale_items si
INNER JOIN sales s ON si.sale_id = s.id
INNER JOIN products p ON si.product_id = p.id
INNER JOIN sales_channels sc ON s.channel_id = sc.id
INNER JOIN stores st ON s.store_id = st.id
WHERE s.sale_date >= :start_date
  AND s.sale_date <= :end_date
  AND s.payment_status = 'completed'
  -- Filtros opcionais adicionados dinamicamente
GROUP BY p.id, p.product_code, p.name, p.category, p.brand
ORDER BY total_revenue DESC, total_orders DESC, total_quantity DESC
LIMIT :limit
```

## 🛡️ Validações Implementadas

1. **Validação de datas**: `start_date` deve ser menor ou igual a `end_date`
2. **Limite de resultados**: Máximo 100 produtos por requisição
3. **Sessão read-only**: Utiliza `get_db_read_only()` para segurança
4. **Tratamento de erros**: HTTPException com códigos de status apropriados
5. **Logging**: Log detalhado de erros para debugging

## 📊 Métricas Retornadas

- **total_orders**: Número total de pedidos que contêm o produto
- **total_quantity**: Quantidade total vendida do produto
- **total_revenue**: Receita total gerada pelo produto
- **avg_price**: Preço médio de venda do produto
- **avg_order_quantity**: Quantidade média por pedido

## 🎯 Performance

- Utiliza **sessão read-only** para otimização
- **Pool de conexões** do SQLAlchemy para performance
- **Índices** otimizados no banco de dados
- **Queries parametrizadas** para cache de planos
- **Limite máximo** de 100 resultados para evitar sobrecarga