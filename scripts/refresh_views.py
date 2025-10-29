#!/usr/bin/env python3
"""
Materialized Views Refresh Script

This script refreshes the materialized views in the database to keep
analytics data up-to-date. Can be run manually or scheduled via cron.

Usage:
    python refresh_views.py [options]

Examples:
    # Refresh all views
    python refresh_views.py

    # Refresh specific view only
    python refresh_views.py --view mv_sales_daily

    # Dry run to check what would be refreshed
    python refresh_views.py --dry-run

    # Force non-concurrent refresh
    python refresh_views.py --force-full

    # Quiet mode for cron jobs
    python refresh_views.py --quiet
"""

import os
import sys
import logging
import argparse
import asyncio
import psycopg2
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import json

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # dotenv not available, continue without it
    pass


class MaterializedViewRefresher:
    """
    Class to handle materialized view refresh operations.
    """

    def __init__(self, config: Dict[str, Any]):
        """Initialize the refresher with database configuration."""
        self.config = config
        self.connection = None
        self.logger = self._setup_logging()

        # Available materialized views
        self.available_views = [
            'mv_sales_daily',
            'mv_customer_summary'
        ]

        # Track refresh statistics
        self.stats = {
            'start_time': None,
            'end_time': None,
            'views_refreshed': [],
            'views_failed': [],
            'total_duration': None
        }

    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration."""
        log_level = logging.INFO
        if self.config.get('quiet'):
            log_level = logging.WARNING
        elif self.config.get('verbose'):
            log_level = logging.DEBUG

        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        return logging.getLogger(__name__)

    def _get_db_connection(self):
        """Establish database connection."""
        try:
            # Database configuration from environment or defaults
            db_config = {
                'host': os.getenv('DB_HOST', 'localhost'),
                'port': int(os.getenv('DB_PORT', 5432)),
                'database': os.getenv('DB_NAME', 'nola_db'),
                'user': os.getenv('DB_USER', 'nola_user'),
                'password': os.getenv('DB_PASSWORD', 'nola_password')
            }

            self.logger.debug(
                f"Connecting to database: {db_config['host']}:{db_config['port']}/{db_config['database']}")

            connection = psycopg2.connect(**db_config)
            connection.autocommit = True  # Enable autocommit for DDL operations

            self.logger.info("✅ Database connection established")
            return connection

        except Exception as e:
            self.logger.error(f"❌ Failed to connect to database: {e}")
            raise

    def _check_view_exists(self, view_name: str) -> bool:
        """Check if a materialized view exists."""
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT COUNT(*) 
                FROM pg_matviews 
                WHERE schemaname = 'public' AND matviewname = %s
            """, (view_name,))

            count = cursor.fetchone()[0]
            cursor.close()

            return count > 0

        except Exception as e:
            self.logger.error(
                f"Error checking if view {view_name} exists: {e}")
            return False

    def _get_view_info(self, view_name: str) -> Optional[Dict[str, Any]]:
        """Get information about a materialized view."""
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT 
                    m.matviewname,
                    pg_size_pretty(pg_total_relation_size(c.oid)) as size,
                    pg_stat_get_tuples(c.oid) as row_count,
                    obj_description(c.oid) as description
                FROM pg_matviews m
                JOIN pg_class c ON c.relname = m.matviewname
                WHERE m.schemaname = 'public' AND m.matviewname = %s
            """, (view_name,))

            row = cursor.fetchone()
            cursor.close()

            if row:
                return {
                    'name': row[0],
                    'size': row[1],
                    'row_count': row[2] or 0,
                    'description': row[3]
                }
            return None

        except Exception as e:
            self.logger.error(f"Error getting info for view {view_name}: {e}")
            return None

    def _refresh_view(self, view_name: str, force_full: bool = False) -> bool:
        """Refresh a single materialized view."""
        try:
            if not self._check_view_exists(view_name):
                self.logger.error(
                    f"❌ Materialized view '{view_name}' does not exist")
                return False

            # Get view info before refresh
            view_info = self._get_view_info(view_name)
            if view_info:
                self.logger.info(
                    f"📊 View info: {view_info['size']}, {view_info['row_count']:,} rows")

            cursor = self.connection.cursor()
            start_time = datetime.now()

            # Try concurrent refresh first, fall back to full refresh
            refresh_sql = f"REFRESH MATERIALIZED VIEW"
            if not force_full:
                refresh_sql += " CONCURRENTLY"
            refresh_sql += f" {view_name}"

            self.logger.info(
                f"🔄 Refreshing {view_name}{'(concurrent)' if not force_full else '(full)'}...")

            try:
                cursor.execute(refresh_sql)
                duration = datetime.now() - start_time

                # Get updated info
                updated_info = self._get_view_info(view_name)
                if updated_info:
                    self.logger.info(
                        f"✅ {view_name} refreshed successfully in {duration.total_seconds():.2f}s")
                    self.logger.info(
                        f"📈 Updated: {updated_info['size']}, {updated_info['row_count']:,} rows")
                else:
                    self.logger.info(
                        f"✅ {view_name} refreshed successfully in {duration.total_seconds():.2f}s")

                cursor.close()
                return True

            except psycopg2.Error as concurrent_error:
                if not force_full and "concurrently" in str(concurrent_error).lower():
                    # Retry with full refresh
                    self.logger.warning(
                        f"⚠️ Concurrent refresh failed, trying full refresh...")
                    cursor.close()
                    return self._refresh_view(view_name, force_full=True)
                else:
                    raise concurrent_error

        except Exception as e:
            self.logger.error(f"❌ Failed to refresh {view_name}: {e}")
            if cursor:
                cursor.close()
            return False

    def _refresh_all_views(self, specific_views: Optional[List[str]] = None, force_full: bool = False) -> Dict[str, bool]:
        """Refresh all or specific materialized views."""
        views_to_refresh = specific_views or self.available_views
        results = {}

        self.logger.info(
            f"🚀 Starting refresh of {len(views_to_refresh)} view(s)...")

        for view_name in views_to_refresh:
            if view_name not in self.available_views:
                self.logger.warning(f"⚠️ Unknown view: {view_name}")
                results[view_name] = False
                continue

            success = self._refresh_view(view_name, force_full)
            results[view_name] = success

            if success:
                self.stats['views_refreshed'].append(view_name)
            else:
                self.stats['views_failed'].append(view_name)

        return results

    def _call_refresh_function(self) -> bool:
        """Call the database function to refresh views."""
        try:
            cursor = self.connection.cursor()
            start_time = datetime.now()

            self.logger.info(
                "🔄 Calling safe_refresh_analytics_views() function...")
            cursor.execute("SELECT safe_refresh_analytics_views()")

            result = cursor.fetchone()[0]
            duration = datetime.now() - start_time

            cursor.close()

            if "SUCCESS" in result:
                self.logger.info(
                    f"✅ Function completed successfully in {duration.total_seconds():.2f}s")
                self.logger.info(f"📝 Result: {result}")
                return True
            else:
                self.logger.error(f"❌ Function failed: {result}")
                return False

        except Exception as e:
            self.logger.error(f"❌ Failed to call refresh function: {e}")
            return False

    def _generate_report(self, results: Dict[str, bool]) -> None:
        """Generate a summary report of the refresh operation."""
        self.stats['end_time'] = datetime.now()
        self.stats['total_duration'] = (
            self.stats['end_time'] - self.stats['start_time']).total_seconds()

        if not self.config.get('quiet'):
            print("\n" + "="*60)
            print("📊 MATERIALIZED VIEWS REFRESH REPORT")
            print("="*60)
            print(
                f"🕐 Start Time: {self.stats['start_time'].strftime('%Y-%m-%d %H:%M:%S')}")
            print(
                f"🕐 End Time: {self.stats['end_time'].strftime('%Y-%m-%d %H:%M:%S')}")
            print(
                f"⏱️ Total Duration: {self.stats['total_duration']:.2f} seconds")
            print(f"✅ Successful: {len(self.stats['views_refreshed'])}")
            print(f"❌ Failed: {len(self.stats['views_failed'])}")

            if self.stats['views_refreshed']:
                print(f"\n✅ Successfully refreshed:")
                for view in self.stats['views_refreshed']:
                    print(f"   • {view}")

            if self.stats['views_failed']:
                print(f"\n❌ Failed to refresh:")
                for view in self.stats['views_failed']:
                    print(f"   • {view}")

            print("="*60)

        # Save report to file if requested
        if self.config.get('save_report'):
            self._save_report_to_file()

    def _save_report_to_file(self) -> None:
        """Save refresh report to a JSON file."""
        try:
            report_data = {
                'timestamp': self.stats['end_time'].isoformat(),
                'duration_seconds': self.stats['total_duration'],
                'views_refreshed': self.stats['views_refreshed'],
                'views_failed': self.stats['views_failed'],
                'success_rate': len(self.stats['views_refreshed']) / (len(self.stats['views_refreshed']) + len(self.stats['views_failed'])) if (self.stats['views_refreshed'] or self.stats['views_failed']) else 0
            }

            report_file = f"refresh_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

            with open(report_file, 'w') as f:
                json.dump(report_data, f, indent=2)

            self.logger.info(f"📝 Report saved to: {report_file}")

        except Exception as e:
            self.logger.error(f"Failed to save report: {e}")

    def run(self) -> bool:
        """Main execution method."""
        self.stats['start_time'] = datetime.now()

        try:
            # Establish database connection
            self.connection = self._get_db_connection()

            if self.config.get('dry_run'):
                self.logger.info(
                    "🔍 DRY RUN MODE - No actual refresh will be performed")
                for view in self.available_views:
                    view_info = self._get_view_info(view)
                    if view_info:
                        self.logger.info(
                            f"📊 {view}: {view_info['size']}, {view_info['row_count']:,} rows")
                return True

            # Choose refresh method
            if self.config.get('use_function'):
                # Use the database function
                success = self._call_refresh_function()
                if success:
                    self.stats['views_refreshed'] = self.available_views
                else:
                    self.stats['views_failed'] = self.available_views
                results = {view: success for view in self.available_views}
            else:
                # Refresh individual views
                specific_views = self.config.get('views')
                results = self._refresh_all_views(
                    specific_views=specific_views,
                    force_full=self.config.get('force_full', False)
                )

            # Generate report
            self._generate_report(results)

            # Determine overall success
            overall_success = len(self.stats['views_failed']) == 0

            if overall_success:
                self.logger.info("🎉 All views refreshed successfully!")
            else:
                self.logger.error(
                    f"⚠️ {len(self.stats['views_failed'])} view(s) failed to refresh")

            return overall_success

        except Exception as e:
            self.logger.error(f"❌ Refresh operation failed: {e}")
            return False

        finally:
            if self.connection:
                self.connection.close()
                self.logger.debug("Database connection closed")


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Refresh materialized views in the analytics database",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python refresh_views.py                          # Refresh all views
  python refresh_views.py --view mv_sales_daily    # Refresh specific view
  python refresh_views.py --dry-run                # Check what would be refreshed
  python refresh_views.py --force-full             # Force non-concurrent refresh
  python refresh_views.py --quiet                  # Quiet mode for cron
  python refresh_views.py --use-function           # Use database function
        """
    )

    parser.add_argument(
        '--view', '--views',
        nargs='*',
        help='Specific view(s) to refresh (default: all views)'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be refreshed without actually doing it'
    )

    parser.add_argument(
        '--force-full',
        action='store_true',
        help='Force full refresh instead of concurrent (slower but more reliable)'
    )

    parser.add_argument(
        '--use-function',
        action='store_true',
        help='Use the safe_refresh_analytics_views() database function'
    )

    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress output (useful for cron jobs)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )

    parser.add_argument(
        '--save-report',
        action='store_true',
        help='Save refresh report to JSON file'
    )

    args = parser.parse_args()

    # Configuration from command line arguments
    config = {
        'views': args.view,
        'dry_run': args.dry_run,
        'force_full': args.force_full,
        'use_function': args.use_function,
        'quiet': args.quiet,
        'verbose': args.verbose,
        'save_report': args.save_report
    }

    # Create and run refresher
    refresher = MaterializedViewRefresher(config)
    success = refresher.run()

    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
