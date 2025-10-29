#!/bin/bash

# Database Optimization Script
# This script applies performance optimizations to the database

echo "🚀 Applying database optimizations..."
echo "=================================="

# Check if PostgreSQL is running
if ! pg_isready -h localhost -p 5432; then
    echo "❌ PostgreSQL is not running. Please start PostgreSQL first."
    exit 1
fi

# Set database connection parameters
DB_HOST=${DB_HOST:-localhost}
DB_PORT=${DB_PORT:-5432}
DB_NAME=${DB_NAME:-nola_db}
DB_USER=${DB_USER:-nola_user}

echo "📊 Connecting to database: $DB_NAME on $DB_HOST:$DB_PORT"

# Apply optimizations
echo "🔧 Applying performance indexes and materialized views..."
psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -f optimizations.sql

if [ $? -eq 0 ]; then
    echo "✅ Database optimizations applied successfully!"
    echo ""
    echo "📈 Performance improvements include:"
    echo "   • Sales date index (sales_date_idx)"
    echo "   • Sales channel index (sales_channel_idx)" 
    echo "   • Sales store index (sales_store_idx)"
    echo "   • Materialized view for daily sales aggregations (mv_sales_daily)"
    echo "   • Customer summary materialized view (mv_customer_summary)"
    echo "   • Composite indexes for common query patterns"
    echo ""
    echo "🔄 To refresh materialized views regularly, run:"
    echo "   SELECT safe_refresh_analytics_views();"
    echo ""
    echo "📊 To check index usage and view statistics:"
    echo "   SELECT * FROM v_index_usage;"
    echo "   SELECT * FROM v_materialized_view_stats;"
else
    echo "❌ Failed to apply database optimizations"
    exit 1
fi