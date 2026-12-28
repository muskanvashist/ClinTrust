"""Clean one folder and build a fresh SQLite database from it."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from . import clean, config, privacy
from .ingest import Log


def run(data_folder):
    folder = Path(data_folder)
    if not folder.is_dir():
        raise FileNotFoundError(f"Data folder not found: {folder}")
    log, key = Log(), privacy.load_key()

    patients = clean.clean_patients(folder, key, log)
    tables = {
        "conditions": clean.clean_conditions(folder, patients, log),
        "medications": clean.clean_medications(folder, patients, log),
        "observations": clean.clean_observations(folder, patients, log),
    }
    patients["birth_date"] = privacy.shift(patients.birth, patients["shift"])
    columns = ["pid", "birth_date", "name_id", "address_id", "ssn_id", "drivers_id", "passport_id"]
    tables["patients"] = patients[columns]
    rejected = pd.DataFrame(log.rejected, columns=["file", "line", "reason"])
    tables["rejected"] = rejected

    config.OUTPUT.mkdir(parents=True, exist_ok=True)
    temp = config.OUTPUT / "clintrust.tmp"
    temp.unlink(missing_ok=True)
    with closing(sqlite3.connect(temp)) as db:
        for name, table in tables.items():
            table.to_sql(name, db, index=False)
        db.execute("CREATE INDEX obs ON observations (code, pid, date)")
        db.execute("CREATE INDEX con ON conditions (code, pid)")
        db.commit()
    temp.replace(config.OUTPUT / "clintrust.db")

    reasons = rejected.groupby(["file", "reason"]).size()
    report = {
        "files": {
            name: {"read": read, "accepted": len(tables[name]), "rejected": read - len(tables[name])}
            for name, read in log.read.items()
        },
        "rejections": [{"file": f, "reason": r, "rows": int(n)} for (f, r), n in reasons.items()],
        "changes": dict(log.changes),
    }
    rejected.to_csv(config.OUTPUT / "rejected_rows.csv", index=False)
    (config.OUTPUT / "report.json").write_text(json.dumps(report, indent=2))
    return report
