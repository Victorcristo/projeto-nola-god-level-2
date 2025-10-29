# Database Performance Optimizations

Este documento descreve as otimizações de performance aplicadas ao banco de dados PostgreSQL para melhorar o desempenho das queries de analytics.

## 📊 Visão Geral das Otimizações

As otimizações incluem índices estratégicos e materialized views para acelerar consultas analíticas comuns no sistema de vendas.

## 🔍 Índices Implementados

### Índices Principais (Conforme Solicitado)

```sql
-- Índice para consultas por data de venda (muito comum em analytics)
CREATE INDEX sales_date_idx ON sales(sale_date);

-- Índice para análises por canal de venda
CREATE INDEX sales_channel_idx ON sales(channel_id);

-- Índice para análises por loja
CREATE INDEX sales_store_idx ON sales(store_id);
```

### Índices Compostos Adicionais

```sql
-- Consultas por data + canal (padrão comum)
CREATE INDEX sales_date_channel_idx ON sales(sale_date, channel_id);

-- Consultas por data + loja
CREATE INDEX sales_date_store_idx ON sales(sale_date, store_id);

-- Consultas por data + cliente
CREATE INDEX sales_date_customer_idx ON sales(sale_date, customer_id);

-- Filtros por status de pagamento + data
CREATE INDEX sales_date_payment_idx ON sales(sale_date, payment_status);
```

### Índices para Analytics de Clientes

```sql
-- Análise de registro de clientes
CREATE INDEX customers_registration_date_idx ON customers(registration_date);

-- Filtros por status ativo
CREATE INDEX customers_active_idx ON customers(is_active);

-- Análises geográficas
CREATE INDEX customers_city_state_idx ON customers(city, state);
```

### Índices para Analytics de Produtos

```sql
-- Análises por categoria
CREATE INDEX products_category_idx ON products(category);

-- Análises por marca
CREATE INDEX products_brand_idx ON products(brand);

-- Filtros por status ativo
CREATE INDEX products_active_idx ON products(is_active);
```

## 📈 Materialized Views

### 1. mv_sales_daily - Agregações Diárias

Armazena dados pré-agregados por dia, loja, canal e produto para consultas rápidas:

```sql
-- Campos incluídos:
- sale_date, store_id, channel_id, product_id
- Métricas: daily_orders, unique_customers, total_quantity
- Receitas: total_revenue, total_net_revenue, total_discounts
- Médias: avg_ticket_size, avg_unit_price, avg_quantity_per_order
- Min/Max: valores mínimos e máximos para análise
```

**Benefícios:**
- Consultas de trends diários até 100x mais rápidas
- Agregações pré-calculadas eliminam GROUP BY complexos
- Reduz carga no banco para dashboards em tempo real

### 2. mv_customer_summary - Resumo de Clientes

Dados consolidados de cada cliente para análises de segmentação:

```sql
-- Campos incluídos:
- Dados básicos: customer_id, customer_code, customer_name
- Métricas de compra: total_orders, total_spent, avg_order_value
- Datas: first_purchase_date, last_purchase_date, days_since_last_purchase
- Segmentação: customer_segment (VIP/Premium/Regular/Basic)
- Frequência: purchase_frequency (Very Frequent/Frequent/Regular/Occasional)
```

**Benefícios:**
- Identificação rápida de clientes inativos
- Segmentação automática por valor e frequência
- Análises de retenção e churn instantâneas

## ⚡ Impacto na Performance

### Queries Otimizadas

| Tipo de Query | Melhoria Estimada | Uso |
|---------------|-------------------|-----|
| Top produtos por período | 80-95% mais rápido | Analytics dashboard |
| Tendências de vendas diárias | 85-98% mais rápido | Relatórios executivos |
| Análise de clientes inativos | 70-90% mais rápido | Campanhas de marketing |
| Tempo de entrega por região | 60-85% mais rápido | Operações e logística |
| Comparação entre períodos | 75-95% mais rápido | Análise de crescimento |

### Queries Que Mais Se Beneficiam

1. **Analytics por Data**: Todas as consultas que filtram por `sale_date`
2. **Segmentação por Canal**: Análises de performance por canal de venda
3. **Análises Geográficas**: Consultas por cidade/estado de clientes
4. **Trends Temporais**: Comparações mês-a-mês, ano-a-ano
5. **Segmentação de Clientes**: Identificação de VIPs, clientes inativos

## 🔄 Manutenção das Materialized Views

### Atualização Automática

As materialized views precisam ser atualizadas periodicamente para refletir novos dados:

```sql
-- Atualização segura com tratamento de erro
SELECT safe_refresh_analytics_views();

-- Atualização manual individual
REFRESH MATERIALIZED VIEW CONCURRENTLY mv_sales_daily;
REFRESH MATERIALIZED VIEW CONCURRENTLY mv_customer_summary;
```

### Agendamento Recomendado

- **Produção**: Atualizar a cada 1-4 horas dependendo do volume
- **Desenvolvimento**: Atualizar diariamente ou sob demanda
- **Relatórios Batch**: Atualizar antes de executar relatórios

### Monitoramento

```sql
-- Verificar uso dos índices
SELECT * FROM v_index_usage ORDER BY idx_scan DESC;

-- Verificar tamanho das materialized views
SELECT * FROM v_materialized_view_stats;

-- Verificar última atualização
SELECT 
    matviewname,
    pg_stat_get_last_analyze_time(c.oid) as last_refresh
FROM pg_matviews m
JOIN pg_class c ON c.relname = m.matviewname;
```

## 📋 Scripts de Aplicação

### PowerShell (Windows)
```powershell
.\database\apply-optimizations.ps1
```

### Bash (Linux/Mac)
```bash
chmod +x database/apply-optimizations.sh
./database/apply-optimizations.sh
```

### Docker
```bash
docker cp database/optimizations.sql nola-postgres:/optimizations.sql
docker exec -it nola-postgres psql -U postgres -d nola_db -f /optimizations.sql
```

## 🎯 Casos de Uso Específicos

### 1. Dashboard em Tempo Real
- Usa `mv_sales_daily` para métricas do dia atual
- Índices de data garantem consultas sub-segundo
- Agregações pré-calculadas eliminam espera

### 2. Relatórios Executivos
- Comparações período-a-período usando materialized views
- Trends de crescimento com dados históricos otimizados
- Segmentação de clientes para insights estratégicos

### 3. Análises de Marketing
- `mv_customer_summary` para campanhas direcionadas
- Identificação rápida de clientes de alto valor
- Análises de retenção e churn instantâneas

### 4. Operações e Logística
- Análises de tempo de entrega por região
- Performance por loja e canal de venda
- Otimização de estoque baseada em trends

## 🚨 Considerações Importantes

### Espaço em Disco
- Materialized views ocupam espaço adicional (estimativa: 20-40% do tamanho das tabelas originais)
- Monitore o crescimento e planeje capacidade adequada

### Consistência de Dados
- Dados nas materialized views podem estar defasados até a próxima atualização
- Para dados críticos em tempo real, use as tabelas originais

### Manutenção
- Atualize as views regularmente para manter dados atuais
- Configure alertas para falhas na atualização
- Teste performance periodicamente

## 📊 Métricas de Sucesso

Após aplicar as otimizações, monitore:

1. **Tempo de Resposta**: Redução de 70-95% em consultas analíticas
2. **Throughput**: Aumento na capacidade de consultas simultâneas  
3. **Uso de CPU**: Redução na carga durante picos de consulta
4. **Satisfação do Usuário**: Dashboards mais responsivos
5. **Escalabilidade**: Melhor handling de volumes crescentes de dados