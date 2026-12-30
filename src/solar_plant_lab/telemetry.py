"""
File: telemetry.py
Creator: Fatemehsadat Mortazavi
Purpose: Load explicitly time-zoned and aligned monitoring CSV data.

Educational implementation; measured and simulated quantities must use identical
physical boundaries, averaging intervals and units.
"""

from pathlib import Path

import numpy as np
import pandas as pd


def read_telemetry(path: str | Path, required: tuple[str, ...]) -> pd.DataFrame:
    """Load a CSV indexed by UTC timestamps, rejecting ambiguous naive times.

    Timestamp strings require Z or ±HH:MM offsets. Numeric required fields may
    contain missing values (preserved); nonnumeric text and infinity are rejected.
    Duplicate and nonmonotone UTC timestamps are rejected rather than sorted.
    """
    table = pd.read_csv(path, dtype={"timestamp": "string"})
    if not {"timestamp", *required}.issubset(table.columns):
        raise ValueError("Missing timestamp or required quantity columns.")
    stamp = table["timestamp"]
    if not stamp.str.contains(r"(?:Z|[+-]\d{2}:\d{2})$", regex=True, na=False).all():
        raise ValueError("All timestamps must have explicit offsets.")
    index = pd.to_datetime(stamp, utc=True, format="mixed", errors="raise")
    if index.isna().any() or index.duplicated().any() or not index.is_monotonic_increasing:
        raise ValueError("Timestamps must be unique and strictly increasing in UTC.")
    result = table.drop(columns="timestamp").copy()
    for col in required:
        result[col] = pd.to_numeric(result[col], errors="raise")
        if np.isinf(result[col].to_numpy(dtype=float)).any():
            raise ValueError(f"Infinite values in {col}.")
    result.index = pd.DatetimeIndex(index, name="timestamp")
    return result


def align_exact(measured, modeled):
    """Require the same timestamps; never silently discard unmatched records."""
    if not measured.index.equals(modeled.index):
        raise ValueError("Measured/model timestamps differ; reconcile boundaries explicitly.")
    return measured.join(modeled, lsuffix="_measured", rsuffix="_modeled", how="left")
