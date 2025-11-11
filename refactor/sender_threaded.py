"""
Clean threaded data sender using the refactored modules.
Simple, readable, debuggable.
"""

import logging
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, '.')
from table_reader import transfer_data
from data_config import MEASUREMENTS
from serializer import generate_rows, process_measurement
from sender import send_row, send_rows_batch

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(threadName)-12s] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# Config
EXCEL_FILE = r'D:\workspace\data_sender\DATAS\4号球6月-7月数据.xlsx'
SHEET = 3
POST_URL = 'http://localhost:8000/write'


def worker_send_measurement(measurement_name: str, df: 'pd.DataFrame', delay: float = 0.5):
    """
    Worker function: send all rows for one measurement (one thread).
    
    Args:
        measurement_name: Name of measurement from config.
        df: Full DataFrame.
        delay: Sleep between rows (seconds).
    """
    logger.info(f"Starting measurement: {measurement_name}")
    
    config = MEASUREMENTS.get(measurement_name)
    if not config:
        logger.error(f"Unknown measurement: {measurement_name}")
        return
    
    try:
        # Filter columns for this measurement
        cols = config['columns']
        df_slice = df[cols].copy()
        
        # Generate and send rows
        def on_row_ready(row):
            time.sleep(delay)
            send_row(row, POST_URL)
        
        count = process_measurement(df, measurement_name, config, on_row_ready)
        logger.info(f"Finished measurement {measurement_name}: {count} rows")
    except Exception:
        logger.exception(f"Error processing measurement {measurement_name}")


def main(num_workers: int = 4, delay: float = 0.5):
    """
    Load data and send all measurements concurrently (one thread per measurement).
    
    Args:
        num_workers: Max concurrent threads.
        delay: Delay between rows in seconds.
    """
    logger.info("Loading data from Excel...")
    df = transfer_data(EXCEL_FILE, errors='coerce', parse_dates=[1], sheet_name=SHEET)
    logger.info(f"Loaded data: {df.shape[0]} rows, {df.shape[1]} columns")
    
    measurements = list(MEASUREMENTS.keys())
    logger.info(f"Measurements to process: {measurements}")
    
    # Run measurements in parallel threads
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        futures = {
            executor.submit(worker_send_measurement, m, df, delay): m
            for m in measurements
        }
        
        for future in as_completed(futures):
            measurement = futures[future]
            try:
                future.result()
                logger.info(f"✓ {measurement} completed")
            except Exception as e:
                logger.error(f"✗ {measurement} failed: {e}")
    
    logger.info("All measurements sent!")


if __name__ == '__main__':
    main(num_workers=4, delay=0.5)
