"""
Simple, pure functions for serialization and sending.
No classes, no global state — just functions that work with data.
"""

import time
from typing import Iterator, Dict, Any
import pandas as pd


def generate_rows(
    df_slice: pd.DataFrame,
    measurement: str,
    column_name: str,
    field_config: Dict[str, Any]
) -> Iterator[Dict]:
    """
    Generate InfluxDB-like row dicts from a DataFrame column.
    
    Args:
        df_slice: DataFrame with 'datetime' column and the target column.
        measurement: Measurement name (e.g., 'OresFeed').
        column_name: Name of the column to serialize (e.g., '给矿量设定值').
        field_config: Dict with 'tags' and 'field_name' keys.
    
    Yields:
        Dict with 'measurement', 'tags', 'fields', 'timestamp' keys.
    """
    tags = field_config['tags']
    field_name = field_config['field_name']
    
    for idx, value in enumerate(df_slice[column_name].items()):
        # Get timestamp from datetime column (if present) or use current time
        if 'datetime' in df_slice.columns:
            ts = int(df_slice['datetime'].iloc[idx].timestamp() * 1e9)
        else:
            ts = int(time.time() * 1e9)
        
        yield {
            'measurement': measurement,
            'tags': tags,
            'fields': {field_name: value},
            'timestamp': ts,
        }


def process_measurement(
    full_df: pd.DataFrame,
    measurement_name: str,
    measurement_config: Dict[str, Any],
    on_row_ready=None
) -> int:
    """
    Process all columns in a measurement and call on_row_ready for each row.
    
    Args:
        full_df: Full DataFrame with all columns.
        measurement_name: Name of measurement (e.g., 'OresFeed').
        measurement_config: Dict from MEASUREMENTS config.
        on_row_ready: Callable that receives a row dict. If None, just counts.
    
    Returns:
        Total number of rows processed.
    """
    cols = measurement_config['columns']
    fields = measurement_config['fields']
    
    # Extract relevant columns for this measurement
    df_slice = full_df[cols].copy()
    
    row_count = 0
    for col_name, field_cfg in fields.items():
        for row in generate_rows(df_slice, measurement_name, col_name, field_cfg):
            if on_row_ready:
                on_row_ready(row)
            row_count += 1
    
    return row_count
