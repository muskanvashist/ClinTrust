"""Show columns and row shape of each CSV: python inspect_data.py <folder>"""
import sys
from pathlib import Path

import pandas as pd

for path in sorted(Path(sys.argv[1]).glob("*.csv")):
    sample = pd.read_csv(path, nrows=200, dtype=str)
    print(f"\n{path.name}\n  columns: {list(sample.columns)}")
    print(f"  blanks in first 200 rows: {sample.isna().sum()[lambda s: s > 0].to_dict()}")
