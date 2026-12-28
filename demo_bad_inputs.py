"""Demo: feed bad inputs to the pipeline and show how it responds."""
import tempfile
from pathlib import Path

from backend import config, pipeline, query
from tests.sample_data import build

BAD_INPUTS = [
    ("HbA1c with unit 'bananas'", "unknown unit for this lab test"),
    ("Impossible date 2023-02-30", "invalid or impossible date"),
    ("Record for unknown patient 'ghost'", "unknown or rejected patient"),
    ("HbA1c of 900%", "HbA1c value not possible"),
    ("The same row twice", "duplicate row"),
]

with tempfile.TemporaryDirectory() as temp:
    config.OUTPUT = Path(temp) / "out"
    build(Path(temp) / "data")
    report = pipeline.run(Path(temp) / "data")
    found = {r["reason"] for r in report["rejections"]}
    for bad, reason in BAD_INPUTS:
        print(f"{bad} -> {'REJECTED: ' + reason if reason in found else 'NOT CAUGHT'}")
    converted = report["changes"].get("lab 4548-4: mmol/mol converted to %", 0)
    print(f"HbA1c in mmol/mol -> CONVERTED to % ({converted} row)")

    guard = query.new_guard()
    everyone = sorted(query.cohort())
    print("Query for one patient ->", guard.check(everyone[:1])["reason"])
    print("Query for everyone but one ->", guard.check(everyone[1:])["reason"])