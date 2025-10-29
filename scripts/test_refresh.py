#!/usr/bin/env python3
"""
Test script for materialized views refresh functionality.

This script tests the refresh_views.py functionality to ensure
everything is working correctly before setting up automated scheduling.

Usage:
    python test_refresh.py
"""

import os
import sys
import subprocess
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_command(command, capture_output=True):
    """Run a command and return the result."""
    try:
        logger.info(f"Running: {' '.join(command)}")
        result = subprocess.run(
            command,
            capture_output=capture_output,
            text=True,
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
        return result
    except Exception as e:
        logger.error(f"Failed to run command: {e}")
        return None


def test_database_connection():
    """Test database connectivity."""
    logger.info("🔍 Testing database connection...")

    result = run_command([
        sys.executable, "refresh_views.py", "--dry-run", "--verbose"
    ])

    if result and result.returncode == 0:
        logger.info("✅ Database connection test passed")
        return True
    else:
        logger.error("❌ Database connection test failed")
        if result:
            logger.error(f"Error output: {result.stderr}")
        return False


def test_views_exist():
    """Test if materialized views exist in database."""
    logger.info("🔍 Testing if materialized views exist...")

    # This will check if views exist without refreshing them
    result = run_command([
        sys.executable, "refresh_views.py", "--dry-run"
    ])

    if result and result.returncode == 0:
        if "mv_sales_daily" in result.stdout and "mv_customer_summary" in result.stdout:
            logger.info("✅ Materialized views exist in database")
            return True
        else:
            logger.warning("⚠️ Some materialized views may be missing")
            logger.info("Output: " + result.stdout)
            return False
    else:
        logger.error("❌ Failed to check materialized views")
        return False


def test_refresh_function():
    """Test refresh using database function."""
    logger.info("🔍 Testing refresh using database function...")

    result = run_command([
        sys.executable, "refresh_views.py", "--use-function", "--verbose"
    ])

    if result and result.returncode == 0:
        logger.info("✅ Database function refresh test passed")
        return True
    else:
        logger.error("❌ Database function refresh test failed")
        if result:
            logger.error(f"Error output: {result.stderr}")
        return False


def test_individual_refresh():
    """Test refreshing individual views."""
    logger.info("🔍 Testing individual view refresh...")

    result = run_command([
        sys.executable, "refresh_views.py", "--view", "mv_sales_daily", "--verbose"
    ])

    if result and result.returncode == 0:
        logger.info("✅ Individual view refresh test passed")
        return True
    else:
        logger.error("❌ Individual view refresh test failed")
        if result:
            logger.error(f"Error output: {result.stderr}")
        return False


def test_full_refresh():
    """Test full refresh of all views."""
    logger.info("🔍 Testing full refresh of all views...")

    result = run_command([
        sys.executable, "refresh_views.py", "--verbose"
    ])

    if result and result.returncode == 0:
        logger.info("✅ Full refresh test passed")
        return True
    else:
        logger.error("❌ Full refresh test failed")
        if result:
            logger.error(f"Error output: {result.stderr}")
        return False


def test_force_full_refresh():
    """Test force full (non-concurrent) refresh."""
    logger.info("🔍 Testing force full refresh...")

    result = run_command([
        sys.executable, "refresh_views.py", "--force-full", "--verbose"
    ])

    if result and result.returncode == 0:
        logger.info("✅ Force full refresh test passed")
        return True
    else:
        logger.error("❌ Force full refresh test failed")
        if result:
            logger.error(f"Error output: {result.stderr}")
        return False


def test_report_generation():
    """Test report generation functionality."""
    logger.info("🔍 Testing report generation...")

    result = run_command([
        sys.executable, "refresh_views.py", "--save-report", "--use-function"
    ])

    if result and result.returncode == 0:
        # Check if report file was created
        import glob
        report_files = glob.glob("refresh_report_*.json")
        if report_files:
            logger.info("✅ Report generation test passed")
            logger.info(f"Report file created: {report_files[-1]}")
            return True
        else:
            logger.error("❌ No report file was created")
            return False
    else:
        logger.error("❌ Report generation test failed")
        return False


def main():
    """Run all tests."""
    print("🧪 MATERIALIZED VIEWS REFRESH - TEST SUITE")
    print("=" * 60)
    print(f"🕐 Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("")

    tests = [
        ("Database Connection", test_database_connection),
        ("Views Existence", test_views_exist),
        ("Database Function Refresh", test_refresh_function),
        ("Individual View Refresh", test_individual_refresh),
        ("Full Refresh", test_full_refresh),
        ("Force Full Refresh", test_force_full_refresh),
        ("Report Generation", test_report_generation),
    ]

    results = {}

    for test_name, test_func in tests:
        print(f"🔬 Running: {test_name}")
        try:
            success = test_func()
            results[test_name] = success
            status = "✅ PASSED" if success else "❌ FAILED"
            print(f"   Result: {status}")
        except Exception as e:
            logger.error(f"Test {test_name} threw exception: {e}")
            results[test_name] = False
            print(f"   Result: ❌ FAILED (Exception)")
        print("")

    # Summary
    print("=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)

    passed = sum(1 for result in results.values() if result)
    total = len(results)

    for test_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")

    print("")
    print(f"📈 Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Refresh functionality is working correctly.")
        print("")
        print("💡 Next steps:")
        print("   • Set up cron job: ./setup_cron.sh")
        print("   • Or Windows task: .\\setup_windows_task.ps1")
        print("   • Monitor logs for any issues")
        return True
    else:
        print("⚠️ Some tests failed. Please check the issues above.")
        print("")
        print("🔧 Troubleshooting:")
        print("   • Ensure database is running")
        print("   • Check database connection settings in .env")
        print("   • Verify materialized views exist (run optimizations.sql)")
        print("   • Check Python dependencies are installed")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
