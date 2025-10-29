# PowerShell script to setup Windows Task Scheduler for materialized views refresh
# This script helps set up automatic refresh of materialized views on Windows

Write-Host "🔧 Setting up Windows Task Scheduler for materialized views refresh..." -ForegroundColor Green

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RefreshScript = Join-Path $ScriptDir "refresh_views.py"

# Check if refresh script exists
if (-not (Test-Path $RefreshScript)) {
    Write-Host "❌ refresh_views.py not found at $RefreshScript" -ForegroundColor Red
    exit 1
}

# Find Python executable
$PythonPath = Get-Command python -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
if (-not $PythonPath) {
    $PythonPath = Get-Command python3 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
}

if (-not $PythonPath) {
    Write-Host "❌ Python not found in PATH" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Found Python at: $PythonPath" -ForegroundColor Green

# Define task configurations
$TaskConfigs = @{
    "Hourly" = @{
        Name = "MaterializedViews-Hourly-Refresh"
        Description = "Refresh materialized views every hour"
        Trigger = "Hourly"
        Arguments = "refresh_views.py --quiet --use-function"
    }
    "Daily" = @{
        Name = "MaterializedViews-Daily-Refresh"
        Description = "Daily refresh with reports at 2 AM"
        Trigger = "Daily"
        Arguments = "refresh_views.py --quiet --save-report"
    }
    "Weekly" = @{
        Name = "MaterializedViews-Weekly-Maintenance"
        Description = "Weekly full refresh on Sunday at 3 AM"
        Trigger = "Weekly"
        Arguments = "refresh_views.py --force-full --save-report"
    }
}

Write-Host ""
Write-Host "📅 Available task schedules:" -ForegroundColor Cyan
Write-Host "1. HOURLY refresh (recommended for production)" -ForegroundColor White
Write-Host "2. DAILY refresh with reports (2 AM)" -ForegroundColor White
Write-Host "3. WEEKLY full refresh (Sunday 3 AM)" -ForegroundColor White
Write-Host ""

# Interactive setup
$SetupTask = Read-Host "Would you like to set up a scheduled task? (y/N)"

if ($SetupTask -match "^[Yy]$") {
    Write-Host ""
    Write-Host "Choose schedule:" -ForegroundColor Yellow
    Write-Host "1) Hourly (every hour)" -ForegroundColor White
    Write-Host "2) Daily (2 AM)" -ForegroundColor White
    Write-Host "3) Weekly (Sunday 3 AM)" -ForegroundColor White
    Write-Host ""
    
    $ScheduleChoice = Read-Host "Enter choice (1-3)"
    
    $SelectedConfig = switch ($ScheduleChoice) {
        "1" { $TaskConfigs["Hourly"]; "Hourly refresh" }
        "2" { $TaskConfigs["Daily"]; "Daily refresh with reports" }
        "3" { $TaskConfigs["Weekly"]; "Weekly full refresh" }
        default { 
            Write-Host "Invalid choice. Exiting." -ForegroundColor Red
            exit 1
        }
    }
    
    $Config = $SelectedConfig[0]
    $Description = $SelectedConfig[1]
    
    Write-Host "Selected: $Description" -ForegroundColor Green
    Write-Host ""
    
    try {
        # Create scheduled task
        Write-Host "Creating scheduled task..." -ForegroundColor Yellow
        
        # Define the action
        $Action = New-ScheduledTaskAction -Execute $PythonPath -Argument $Config.Arguments -WorkingDirectory $ScriptDir
        
        # Define the trigger based on selection
        switch ($ScheduleChoice) {
            "1" {
                # Hourly
                $Trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 1) -RepetitionDuration (New-TimeSpan -Days 365)
            }
            "2" {
                # Daily at 2 AM
                $Trigger = New-ScheduledTaskTrigger -Daily -At "2:00 AM"
            }
            "3" {
                # Weekly on Sunday at 3 AM
                $Trigger = New-ScheduledTaskTrigger -Weekly -WeeksInterval 1 -DaysOfWeek Sunday -At "3:00 AM"
            }
        }
        
        # Define settings
        $Settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Hours 1) -RestartCount 3
        
        # Define principal (run as current user)
        $Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive
        
        # Register the task
        Register-ScheduledTask -TaskName $Config.Name -Action $Action -Trigger $Trigger -Settings $Settings -Principal $Principal -Description $Config.Description -Force
        
        Write-Host "✅ Scheduled task '$($Config.Name)' created successfully!" -ForegroundColor Green
        
        # Show task info
        $Task = Get-ScheduledTask -TaskName $Config.Name
        Write-Host ""
        Write-Host "📋 Task Details:" -ForegroundColor Cyan
        Write-Host "Name: $($Task.TaskName)" -ForegroundColor White
        Write-Host "Description: $($Task.Description)" -ForegroundColor White
        Write-Host "State: $($Task.State)" -ForegroundColor White
        
    } catch {
        Write-Host "❌ Failed to create scheduled task: $_" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "Scheduled task setup skipped." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "📋 Manual commands you can use:" -ForegroundColor Cyan
Write-Host ""
Write-Host "# Test the refresh (dry run)" -ForegroundColor White
Write-Host "python $RefreshScript --dry-run" -ForegroundColor Gray
Write-Host ""
Write-Host "# Refresh all views" -ForegroundColor White
Write-Host "python $RefreshScript" -ForegroundColor Gray
Write-Host ""
Write-Host "# Refresh specific view" -ForegroundColor White
Write-Host "python $RefreshScript --view mv_sales_daily" -ForegroundColor Gray
Write-Host ""
Write-Host "# Force full refresh (slower but more reliable)" -ForegroundColor White
Write-Host "python $RefreshScript --force-full" -ForegroundColor Gray
Write-Host ""
Write-Host "# Use database function (faster)" -ForegroundColor White
Write-Host "python $RefreshScript --use-function" -ForegroundColor Gray
Write-Host ""
Write-Host "# Generate detailed report" -ForegroundColor White
Write-Host "python $RefreshScript --save-report --verbose" -ForegroundColor Gray
Write-Host ""

Write-Host "🎉 Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "💡 Tips:" -ForegroundColor Yellow
Write-Host "• Check Task Scheduler regularly for any failures" -ForegroundColor White
Write-Host "• Adjust schedule based on your data update frequency" -ForegroundColor White
Write-Host "• Use --force-full weekly for maintenance" -ForegroundColor White
Write-Host "• Monitor database performance during refresh operations" -ForegroundColor White
Write-Host ""
Write-Host "📊 To manage tasks:" -ForegroundColor Cyan
Write-Host "• Open Task Scheduler (taskschd.msc)" -ForegroundColor White
Write-Host "• Navigate to Task Scheduler Library" -ForegroundColor White
Write-Host "• Look for MaterializedViews tasks" -ForegroundColor White