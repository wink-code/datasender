from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
import threading
import requests
import logging
import sys
sys.path.insert(0,r'.')
from read_and_send_data import *

VARIABLE_LIST = [globals()[item] for item in globals() if item.startswith('df_') and item is not 'df_Something']

POST_URL = 'http://localhost:8000/write'

logger = logging.getLogger(__name__)

_thread_local = threading.local()

def get_session():
    s = getattr(_thread_local, 'session', None)
    if s is None:
        s = requests.Session()
        _thread_local.session = s
    return s

def send_row(row_json):
    s = get_session()
    try:
        resp = s.post(POST_URL, json=row_json, timeout=5)
        resp.raise_for_status()
        logger.info("sent")
        return True
    except Exception:
        logger.exception("Failed to send data")
        return False

    
def worker_process_series(series_slice, measurement, tags):
    # series_slice is ReadOnlySeries: slice of the original series
    for value in series_slice:
        row = build_payload(value, measurement, tags)
        send_row(row)
    

with ThreadPoolExecutor(max_workers=20) as ex:
    futures = [ex.submit(worker_process_series, chunck, meas,tags) for chunck in chuncks]
    for f in as_completed(futures):
        try:
            f.result()
        except Exception:
            logger.exception("Worker raised an exception")