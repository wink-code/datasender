from concurrent.futures import ProcessPoolExecutor, as_completed
import sys
sys.path.insert(0,r'.')
from read_and_send_data import *
import time
from typing import Generator
import logging
import multiprocessing
import requests

POST_URL = 'http://localhost:8000/write'
# configure module-level logging so child processes (which import this module)
# will get the same basic configuration when spawned (Windows spawn mode).
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    ch = logging.StreamHandler()
    fmt = logging.Formatter('%(asctime)s %(processName)s[%(process)d] %(levelname)s: %(message)s')
    ch.setFormatter(fmt)
    logger.addHandler(ch)


def _worker_send(column: str, period: float):
    # recreate the generator in the child process
    # (logging is configured at module import so child processes will use the same formatter)
    gen = df_OresFeed.gen_row_to_json(column)
    for ele in gen:
        time.sleep(period)
            # send data
        payload = ele
        try:
            resp = requests.post(POST_URL, json=payload, timeout=5)
            resp.raise_for_status()
        except Exception:
            logger.exception(f"Failed to send data for column {column}")
        else:
            print(f"Finished sending data for column {column}")
        logger.info(f"[{column}] {ele}")


if __name__ == '__main__':
    # NOTE: generators are not picklable. Don't create generators in the main process
    # and pass them into ProcessPoolExecutor. Instead pass a picklable identifier
    # (here: the column name) and create the generator inside the worker.
    columns = list(df_OresFeed.df.columns[1:])

    with ProcessPoolExecutor() as executor:
        # submit the worker (pass simple strings so args are picklable)
        futures = [executor.submit(_worker_send, col, 0.5) for col in columns]

        # iterate completed futures to surface exceptions (if any)
        for fut in as_completed(futures):
            try:
                fut.result()
            except Exception:
                # log full traceback for easier debugging
                logger.exception("Worker raised an exception")
