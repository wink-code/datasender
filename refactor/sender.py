"""
Sender module: handles HTTP posting with retry and logging.
Thread-safe: each thread should have its own session.
"""

import logging
import requests
import threading
from typing import Dict, Any

logger = logging.getLogger(__name__)

_thread_local = threading.local()


def get_session(base_url='http://localhost:8000') -> requests.Session:
    """Get or create a thread-local requests.Session."""
    s = getattr(_thread_local, 'session', None)
    if s is None:
        s = requests.Session()
        _thread_local.session = s
    return s


def send_row(row: Dict[str, Any], url: str, timeout: int = 5) -> bool:
    """
    Send a single row via HTTP POST.
    
    Args:
        row: Row dict with 'measurement', 'tags', 'fields', 'timestamp'.
        url: HTTP endpoint URL.
        timeout: Request timeout in seconds.
    
    Returns:
        True if successful, False otherwise.
    """
    session = get_session()
    try:
        resp = session.post(url, json=row, timeout=timeout)
        resp.raise_for_status()
        logger.debug(f"Sent row for {row.get('measurement', '?')}")
        return True
    except requests.exceptions.Timeout:
        logger.error(f"Timeout sending row: {row.get('measurement', '?')}")
        return False
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to send row: {e}")
        return False
    except Exception as e:
        logger.exception(f"Unexpected error sending row: {e}")
        return False


def send_rows_batch(
    rows_iterator,
    url: str,
    batch_size: int = 100,
    on_error=None
) -> tuple[int, int]:
    """
    Send rows from an iterator, with basic batching and error tracking.
    
    Args:
        rows_iterator: Iterator of row dicts.
        url: HTTP endpoint.
        batch_size: How many rows to process before logging.
        on_error: Optional callback for failed rows.
    
    Returns:
        Tuple of (total_sent, total_failed).
    """
    sent, failed = 0, 0
    batch = 0
    
    for row in rows_iterator:
        if send_row(row, url):
            sent += 1
        else:
            failed += 1
            if on_error:
                on_error(row)
        
        batch += 1
        if batch % batch_size == 0:
            logger.info(f"Progress: sent {sent}, failed {failed}")
    
    logger.info(f"Batch complete: sent {sent}, failed {failed}")
    return sent, failed
