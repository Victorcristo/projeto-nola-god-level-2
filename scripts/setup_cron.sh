#!/bin/bash

# Cron job setup script for materialized views refresh
# This script helps set up automatic refresh of materialized views

echo "🔧 Setting up cron job for materialized views refresh..."

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REFRESH_SCRIPT="$SCRIPT_DIR/refresh_views.py"

# Check if refresh script exists
if [ ! -f "$REFRESH_SCRIPT" ]; then
    echo "❌ refresh_views.py not found at $REFRESH_SCRIPT"
    exit 1
fi

# Make script executable
chmod +x "$REFRESH_SCRIPT"

# Python path (adjust if needed)
PYTHON_PATH=$(which python3)
if [ -z "$PYTHON_PATH" ]; then
    PYTHON_PATH=$(which python)
fi

if [ -z "$PYTHON_PATH" ]; then
    echo "❌ Python not found in PATH"
    exit 1
fi

echo "✅ Found Python at: $PYTHON_PATH"

# Create cron job entries
CRON_JOB_HOURLY="0 * * * * cd $SCRIPT_DIR && $PYTHON_PATH refresh_views.py --quiet --use-function"
CRON_JOB_DAILY="0 2 * * * cd $SCRIPT_DIR && $PYTHON_PATH refresh_views.py --quiet --save-report"
CRON_JOB_WEEKLY="0 3 * * 0 cd $SCRIPT_DIR && $PYTHON_PATH refresh_views.py --force-full --save-report"

echo ""
echo "📅 Suggested cron job schedules:"
echo ""
echo "1. HOURLY refresh (recommended for production):"
echo "   $CRON_JOB_HOURLY"
echo ""
echo "2. DAILY refresh with reports:"
echo "   $CRON_JOB_DAILY"
echo ""
echo "3. WEEKLY full refresh (maintenance):"
echo "   $CRON_JOB_WEEKLY"
echo ""

# Interactive setup
read -p "Would you like to set up a cron job? (y/N): " setup_cron

if [[ $setup_cron =~ ^[Yy]$ ]]; then
    echo ""
    echo "Choose schedule:"
    echo "1) Hourly (every hour)"
    echo "2) Daily (2 AM)"
    echo "3) Weekly (Sunday 3 AM)"
    echo "4) Custom"
    echo ""
    read -p "Enter choice (1-4): " schedule_choice
    
    case $schedule_choice in
        1)
            SELECTED_CRON="$CRON_JOB_HOURLY"
            echo "Selected: Hourly refresh"
            ;;
        2)
            SELECTED_CRON="$CRON_JOB_DAILY"
            echo "Selected: Daily refresh with reports"
            ;;
        3)
            SELECTED_CRON="$CRON_JOB_WEEKLY"
            echo "Selected: Weekly full refresh"
            ;;
        4)
            echo "Enter custom cron schedule (e.g., '*/30 * * * *' for every 30 minutes):"
            read -p "Cron schedule: " custom_schedule
            SELECTED_CRON="$custom_schedule cd $SCRIPT_DIR && $PYTHON_PATH refresh_views.py --quiet"
            echo "Selected: Custom schedule"
            ;;
        *)
            echo "Invalid choice. Exiting."
            exit 1
            ;;
    esac
    
    # Add to crontab
    echo ""
    echo "Adding to crontab..."
    (crontab -l 2>/dev/null; echo "$SELECTED_CRON") | crontab -
    
    if [ $? -eq 0 ]; then
        echo "✅ Cron job added successfully!"
        echo ""
        echo "Current crontab:"
        crontab -l | grep -E "(refresh_views|materialized)"
    else
        echo "❌ Failed to add cron job"
        exit 1
    fi
else
    echo "Cron job setup skipped."
fi

echo ""
echo "📋 Manual commands you can use:"
echo ""
echo "# Test the refresh (dry run)"
echo "$PYTHON_PATH $REFRESH_SCRIPT --dry-run"
echo ""
echo "# Refresh all views"
echo "$PYTHON_PATH $REFRESH_SCRIPT"
echo ""
echo "# Refresh specific view"
echo "$PYTHON_PATH $REFRESH_SCRIPT --view mv_sales_daily"
echo ""
echo "# Force full refresh (slower but more reliable)"
echo "$PYTHON_PATH $REFRESH_SCRIPT --force-full"
echo ""
echo "# Use database function (faster)"
echo "$PYTHON_PATH $REFRESH_SCRIPT --use-function"
echo ""
echo "# Generate detailed report"
echo "$PYTHON_PATH $REFRESH_SCRIPT --save-report --verbose"
echo ""

echo "🎉 Setup complete!"
echo ""
echo "💡 Tips:"
echo "• Check logs regularly for any refresh failures"
echo "• Adjust schedule based on your data update frequency"
echo "• Use --force-full weekly for maintenance"
echo "• Monitor database performance during refresh operations"