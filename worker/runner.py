import os
import sys
import schedule
import time
import logging
from datetime import datetime

# Add the backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from backend.app import create_app, db
from worker.jobs.ingestion import ingest_symbol_universe, ingest_intraday_bars, ingest_daily_bars
from worker.jobs.indicators import compute_indicator_snapshots
from worker.jobs.scanner import run_scan_definitions, generate_alerts
from worker.jobs.maintenance import cleanup_old_intraday_data, backfill_missing_history

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main worker entry point"""
    app = create_app()
    
    with app.app_context():
        logger.info("Starting Stock Scanner Worker...")
        
        # Schedule jobs
        schedule.every(1).minutes.do(ingest_intraday_bars)
        schedule.every(2).minutes.do(compute_indicator_snapshots)
        schedule.every(5).minutes.do(run_scan_definitions)
        schedule.every(5).minutes.do(generate_alerts)
        schedule.every(15).minutes.do(cleanup_old_intraday_data)
        schedule.every(1).hours.do(ingest_daily_bars)
        schedule.every(6).hours.do(backfill_missing_history)
        schedule.every(1).days.do(ingest_symbol_universe)
        
        # Run initial jobs
        logger.info("Running initial jobs...")
        try:
            ingest_symbol_universe()
            ingest_daily_bars()
            compute_indicator_snapshots()
            run_scan_definitions()
            logger.info("Initial jobs completed successfully")
        except Exception as e:
            logger.error(f"Error running initial jobs: {e}")
        
        # Main loop
        logger.info("Worker started. Waiting for scheduled jobs...")
        while True:
            try:
                schedule.run_pending()
                time.sleep(30)  # Check every 30 seconds
            except KeyboardInterrupt:
                logger.info("Worker stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in worker main loop: {e}")
                time.sleep(60)  # Wait 1 minute before retrying

if __name__ == '__main__':
    main()
