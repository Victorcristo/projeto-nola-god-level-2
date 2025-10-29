-- Database Optimizations for Analytics Queries
-- Created: 2025-10-29
-- Purpose: Create indexes and materialized views to optimize analytics performance

-- =====================================================
-- PERFORMANCE INDEXES
-- =====================================================

-- Sales table indexes for analytics optimization
-- These indexes will significantly improve query performance for date-based analytics

-- Index for sale_date queries (most common filter in analytics)
CREATE INDEX IF NOT EXISTS sales_date_idx ON sales(sale_date);

-- Index for channel-based analytics
CREATE INDEX IF NOT EXISTS sales_channel_idx ON sales(channel_id);

-- Index for store-based analytics  
CREATE INDEX IF NOT EXISTS sales_store_idx ON sales(store_id);

-- Composite indexes for common query patterns
CREATE INDEX IF NOT EXISTS sales_date_channel_idx ON sales(sale_date, channel_id);
CREATE INDEX IF NOT EXISTS sales_date_store_idx ON sales(sale_date, store_id);
CREATE INDEX IF NOT EXISTS sales_date_customer_idx ON sales(sale_date, customer_id);

-- Index for payment status filtering (analytics usually filter completed sales)
CREATE INDEX IF NOT EXISTS sales_payment_status_idx ON sales(payment_status);

-- Composite index for date range and payment status (very common pattern)
CREATE INDEX IF NOT EXISTS sales_date_payment_idx ON sales(sale_date, payment_status);

-- Sale items indexes for product analytics
CREATE INDEX IF NOT EXISTS sale_items_product_date_idx ON sale_items(product_id, created_at);

-- Customer analysis indexes
CREATE INDEX IF NOT EXISTS customers_registration_date_idx ON customers(registration_date);
CREATE INDEX IF NOT EXISTS customers_active_idx ON customers(is_active);
CREATE INDEX IF NOT EXISTS customers_city_state_idx ON customers(city, state);

-- Product analysis indexes
CREATE INDEX IF NOT EXISTS products_category_idx ON products(category);
CREATE INDEX IF NOT EXISTS products_brand_idx ON products(brand);
CREATE INDEX IF NOT EXISTS products_active_idx ON products(is_active);

-- =====================================================
-- MATERIALIZED VIEW FOR DAILY SALES AGGREGATIONS
-- =====================================================

-- Drop materialized view if exists (for updates)
DROP MATERIALIZED VIEW IF EXISTS mv_sales_daily;

-- Create materialized view for daily sales aggregations
CREATE MATERIALIZED VIEW mv_sales_daily AS
SELECT 
    s.sale_date,
    s.store_id,
    st.store_code,
    st.name as store_name,
    st.city as store_city,
    st.state as store_state,
    s.channel_id,
    sc.channel_code,
    sc.name as channel_name,
    si.product_id,
    p.product_code,
    p.name as product_name,
    p.category as product_category,
    p.brand as product_brand,
    -- Sales metrics
    COUNT(DISTINCT s.id) as daily_orders,
    COUNT(DISTINCT s.customer_id) as unique_customers,
    SUM(si.quantity) as total_quantity,
    SUM(si.total_amount) as total_revenue,
    SUM(s.net_amount) as total_net_revenue,
    SUM(s.discount_amount) as total_discounts,
    SUM(s.tax_amount) as total_taxes,
    -- Average metrics
    AVG(s.net_amount) as avg_ticket_size,
    AVG(si.unit_price) as avg_unit_price,
    AVG(si.quantity) as avg_quantity_per_order,
    -- Min/Max metrics for analysis
    MIN(s.net_amount) as min_order_value,
    MAX(s.net_amount) as max_order_value,
    MIN(si.unit_price) as min_unit_price,
    MAX(si.unit_price) as max_unit_price
FROM sales s
INNER JOIN sale_items si ON s.id = si.sale_id
INNER JOIN stores st ON s.store_id = st.id
INNER JOIN sales_channels sc ON s.channel_id = sc.id
INNER JOIN products p ON si.product_id = p.id
WHERE s.payment_status = 'completed'
  AND s.sale_date IS NOT NULL
GROUP BY 
    s.sale_date,
    s.store_id, st.store_code, st.name, st.city, st.state,
    s.channel_id, sc.channel_code, sc.name,
    si.product_id, p.product_code, p.name, p.category, p.brand;

-- Create indexes on materialized view for fast querying
CREATE INDEX mv_sales_daily_date_idx ON mv_sales_daily(sale_date);
CREATE INDEX mv_sales_daily_store_idx ON mv_sales_daily(store_id);
CREATE INDEX mv_sales_daily_channel_idx ON mv_sales_daily(channel_id);
CREATE INDEX mv_sales_daily_product_idx ON mv_sales_daily(product_id);
CREATE INDEX mv_sales_daily_category_idx ON mv_sales_daily(product_category);
CREATE INDEX mv_sales_daily_brand_idx ON mv_sales_daily(product_brand);

-- Composite indexes for common analytics queries
CREATE INDEX mv_sales_daily_date_channel_idx ON mv_sales_daily(sale_date, channel_id);
CREATE INDEX mv_sales_daily_date_store_idx ON mv_sales_daily(sale_date, store_id);
CREATE INDEX mv_sales_daily_date_product_idx ON mv_sales_daily(sale_date, product_id);
CREATE INDEX mv_sales_daily_date_category_idx ON mv_sales_daily(sale_date, product_category);

-- =====================================================
-- ADDITIONAL MATERIALIZED VIEWS FOR SPECIALIZED ANALYTICS
-- =====================================================

-- Customer purchase summary materialized view
DROP MATERIALIZED VIEW IF EXISTS mv_customer_summary;

CREATE MATERIALIZED VIEW mv_customer_summary AS
SELECT 
    c.id as customer_id,
    c.customer_code,
    c.first_name || ' ' || c.last_name as customer_name,
    c.email,
    c.phone,
    c.city,
    c.state,
    c.registration_date,
    c.is_active,
    -- Purchase metrics
    COUNT(s.id) as total_orders,
    SUM(s.net_amount) as total_spent,
    AVG(s.net_amount) as avg_order_value,
    MIN(s.sale_date) as first_purchase_date,
    MAX(s.sale_date) as last_purchase_date,
    CURRENT_DATE - MAX(s.sale_date) as days_since_last_purchase,
    -- Customer segmentation
    CASE 
        WHEN SUM(s.net_amount) >= 5000 THEN 'VIP'
        WHEN SUM(s.net_amount) >= 2000 THEN 'Premium'
        WHEN SUM(s.net_amount) >= 500 THEN 'Regular'
        ELSE 'Basic'
    END as customer_segment,
    -- Purchase frequency
    CASE 
        WHEN COUNT(s.id) >= 20 THEN 'Very Frequent'
        WHEN COUNT(s.id) >= 10 THEN 'Frequent'
        WHEN COUNT(s.id) >= 5 THEN 'Regular'
        ELSE 'Occasional'
    END as purchase_frequency
FROM customers c
LEFT JOIN sales s ON c.id = s.customer_id AND s.payment_status = 'completed'
WHERE c.is_active = true
GROUP BY c.id, c.customer_code, c.first_name, c.last_name, 
         c.email, c.phone, c.city, c.state, c.registration_date, c.is_active;

-- Indexes for customer summary
CREATE INDEX mv_customer_summary_segment_idx ON mv_customer_summary(customer_segment);
CREATE INDEX mv_customer_summary_frequency_idx ON mv_customer_summary(purchase_frequency);
CREATE INDEX mv_customer_summary_last_purchase_idx ON mv_customer_summary(last_purchase_date);
CREATE INDEX mv_customer_summary_days_since_idx ON mv_customer_summary(days_since_last_purchase);
CREATE INDEX mv_customer_summary_total_spent_idx ON mv_customer_summary(total_spent);

-- =====================================================
-- FUNCTIONS FOR MATERIALIZED VIEW REFRESH
-- =====================================================

-- Function to refresh all materialized views
CREATE OR REPLACE FUNCTION refresh_analytics_views()
RETURNS void AS $$
BEGIN
    -- Refresh materialized views concurrently (if possible)
    REFRESH MATERIALIZED VIEW CONCURRENTLY mv_sales_daily;
    REFRESH MATERIALIZED VIEW CONCURRENTLY mv_customer_summary;
    
    -- Log refresh
    RAISE NOTICE 'Analytics materialized views refreshed at %', NOW();
END;
$$ LANGUAGE plpgsql;

-- Function to refresh views with error handling
CREATE OR REPLACE FUNCTION safe_refresh_analytics_views()
RETURNS text AS $$
DECLARE
    result_msg text;
BEGIN
    BEGIN
        -- Try concurrent refresh first
        REFRESH MATERIALIZED VIEW CONCURRENTLY mv_sales_daily;
        REFRESH MATERIALIZED VIEW CONCURRENTLY mv_customer_summary;
        result_msg := 'SUCCESS: Analytics views refreshed concurrently at ' || NOW();
    EXCEPTION WHEN OTHERS THEN
        -- Fallback to non-concurrent refresh
        BEGIN
            REFRESH MATERIALIZED VIEW mv_sales_daily;
            REFRESH MATERIALIZED VIEW mv_customer_summary;
            result_msg := 'SUCCESS: Analytics views refreshed (non-concurrent) at ' || NOW();
        EXCEPTION WHEN OTHERS THEN
            result_msg := 'ERROR: Failed to refresh analytics views - ' || SQLERRM;
        END;
    END;
    
    RETURN result_msg;
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- PERFORMANCE ANALYSIS QUERIES
-- =====================================================

-- Query to check index usage
CREATE OR REPLACE VIEW v_index_usage AS
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_tup_read,
    idx_tup_fetch,
    idx_scan
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;

-- Query to check materialized view sizes
CREATE OR REPLACE VIEW v_materialized_view_stats AS
SELECT 
    schemaname,
    matviewname,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||matviewname)) as size,
    pg_stat_get_tuples(c.oid) as row_count
FROM pg_matviews m
JOIN pg_class c ON c.relname = m.matviewname
WHERE schemaname = 'public';

-- =====================================================
-- COMMENTS AND DOCUMENTATION
-- =====================================================

COMMENT ON MATERIALIZED VIEW mv_sales_daily IS 
'Daily sales aggregations by date, store, channel, and product for fast analytics queries';

COMMENT ON MATERIALIZED VIEW mv_customer_summary IS 
'Customer purchase summary with segmentation and frequency analysis';

COMMENT ON FUNCTION refresh_analytics_views() IS 
'Refreshes all analytics materialized views - should be run periodically';

COMMENT ON FUNCTION safe_refresh_analytics_views() IS 
'Safely refreshes analytics views with error handling and fallback options';

-- =====================================================
-- INITIAL DATA REFRESH
-- =====================================================

-- Refresh the materialized views to populate with existing data
SELECT safe_refresh_analytics_views();

-- Display refresh result
\echo 'Analytics optimization setup complete!'
\echo 'Materialized views created and populated.'
\echo 'Run SELECT safe_refresh_analytics_views(); periodically to update data.'