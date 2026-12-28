"""Read CSV files in chunks and record every rejected row."""
import json
from collections import Counter

import pandas as pd

from . import config


class Log:
    """Keeps rejected rows (without their contents) and cleaning counts."""

    def __init__(self):
        self.rejected = []  # (file, line, reason)
        self.changes = Counter()
        self.read = Counter()

    def reject(self, name, frame, mask, reason):
        """Record rows matching mask and return the remaining rows."""
        self.rejected.extend((name, int(line), reason) for line in frame.index[mask])
        return frame[~mask]

    def change(self, rule, count):
        if count:
            self.changes[rule] += int(count)


def read_file(folder, name, log):
    """Yield chunks with standard column names. Exact duplicate rows are removed."""
    path = folder / f"{name}.csv"
    if not path.is_file():
        raise FileNotFoundError(f"Missing file: {path}")
    columns = json.loads(config.COLUMN_MAP.read_text())[name]
    header = pd.read_csv(path, nrows=0).columns
    missing = [actual for actual in columns.values() if actual not in header]
    if missing:
        raise ValueError(f"{name}.csv is missing columns: {missing}")

    rename = {actual: standard for standard, actual in columns.items()}
    seen = set()
    for chunk in pd.read_csv(path, dtype=str, keep_default_na=False, chunksize=config.CHUNK_SIZE):
        chunk.index += 2  # line number in the CSV (header is line 1)
        log.read[name] += len(chunk)
        hashes = pd.util.hash_pandas_object(chunk, index=False)
        repeated = hashes.duplicated() | hashes.isin(seen)
        seen.update(hashes)
        chunk = log.reject(name, chunk, repeated, "duplicate row")
        yield chunk[list(rename)].rename(columns=rename).apply(lambda c: c.str.strip())
