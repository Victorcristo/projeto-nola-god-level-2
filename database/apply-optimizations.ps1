# Database Optimization Script for Windows PowerShell
# This script applies performance optimizations to the database

Write-Host "🚀 Applying database optimizations..." -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Yellow

# Set database connection parameters from environment or defaults
$DB_HOST = if ($env:DB_HOST) { $env:DB_HOST } else { "localhost" }
$DB_PORT = if ($env:DB_PORT) { $env:DB_PORT } else { "5432" }
$DB_NAME = if ($env:DB_NAME) { $env:DB_NAME } else { "nola_db" }
$DB_USER = if ($env:DB_USER) { $env:DB_USER } else { "nola_user" }

Write-Host "📊 Connecting to database: $DB_NAME on ${DB_HOST}:${DB_PORT}" -ForegroundColor Cyan

# Check if running from correct directory
if (-not (Test-Path "optimizations.sql")) {
    Write-Host "❌ optimizations.sql not found. Please run this script from the database directory." -ForegroundColor Red
    exit 1
}

# Apply optimizations using psql
Write-Host "🔧 Applying performance indexes and materialized views..." -ForegroundColor Yellow

try {
    # Run the optimization script
    $env:PGPASSWORD = $env:DB_PASSWORD
    & psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -f optimizations.sql
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "✅ Database optimizations applied successfully!" -ForegroundColor Green
        Write-Host ""
        Write-Host "📈 Performance improvements include:" -ForegroundColor Cyan
        Write-Host "   • Sales date index (sales_date_idx)" -ForegroundColor White
        Write-Host "   • Sales channel index (sales_channel_idx)" -ForegroundColor White
        Write-Host "   • Sales store index (sales_store_idx)" -ForegroundColor White
        Write-Host "   • Materialized view for daily sales aggregations (mv_sales_daily)" -ForegroundColor White
        Write-Host "   • Customer summary materialized view (mv_customer_summary)" -ForegroundColor White
        Write-Host "   • Composite indexes for common query patterns" -ForegroundColor White
        Write-Host ""
        Write-Host "🔄 To refresh materialized views regularly, run:" -ForegroundColor Yellow
        Write-Host "   SELECT safe_refresh_analytics_views();" -ForegroundColor White
        Write-Host ""
        Write-Host "📊 To check index usage and view statistics:" -ForegroundColor Yellow
        Write-Host "   SELECT * FROM v_index_usage;" -ForegroundColor White
        Write-Host "   SELECT * FROM v_materialized_view_stats;" -ForegroundColor White
        Write-Host ""
        Write-Host "🐳 If using Docker, you can also run:" -ForegroundColor Cyan
        Write-Host "   docker exec -it projeto-nola-god-level-2-db-1 psql -U nola_user -d nola_db -c 'SELECT safe_refresh_analytics_views();'" -ForegroundColor White
    } else {
        throw "psql command failed with exit code $LASTEXITCODE"
    }
} catch {
    Write-Host ""
    Write-Host "❌ Failed to apply database optimizations: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "💡 Troubleshooting tips:" -ForegroundColor Yellow
    Write-Host "   • Make sure PostgreSQL is running" -ForegroundColor White
    Write-Host "   • Check database connection parameters" -ForegroundColor White
    Write-Host "   • Verify user permissions" -ForegroundColor White
    Write-Host "   • If using Docker: docker-compose up -d db" -ForegroundColor White
    exit 1
}