"""Privacy receipt: python check_privacy.py <data folder>"""
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import pandas as pd

from backend import config

FIELDS = ["Id", "FIRST", "LAST", "ADDRESS", "SSN", "DRIVERS", "PASSPORT"]


def stored_values():
    """Every distinct value in every column of the cleaned database."""
    values = set()
    with closing(sqlite3.connect(config.OUTPUT / "clintrust.db")) as db:
        for (table,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
            for column in db.execute(f"PRAGMA table_info({table})").fetchall():
                query = f'SELECT DISTINCT "{column[1]}" FROM {table}'
                values.update(str(v) for (v,) in db.execute(query))
    return values


def main():
    if len(sys.argv) != 2 or not (config.OUTPUT / "clintrust.db").exists():
        sys.exit("Run the pipeline first, then: python check_privacy.py <data folder>")
    patients = pd.read_csv(Path(sys.argv[1]) / "patients.csv", dtype=str, keep_default_na=False)
    stored = stored_values()
    reports = "".join((config.OUTPUT / n).read_text() for n in ["report.json", "rejected_rows.csv"])

    print("PRIVACY RECEIPT")
    total = 0
    for field in FIELDS:
        originals = set(patients[field]) - {""}
        found = originals & stored
        if field in ("Id", "ADDRESS", "SSN"):  # long values: also search inside the reports
            found |= {v for v in originals if v in reports}
        total += len(found)
        print(f"{field:<9} checked: {len(originals):>6}   found in outputs: {len(found)}")
    print("PASS: no original identifier found." if not total else f"FAIL: {total} identifiers found.")


if __name__ == "__main__":
    main()