"""Flexible patient queries. Patient IDs stay inside this module and the Guard."""
import sqlite3
from contextlib import closing

from . import config
from .privacy import Guard

OFFICIAL = {
    "diagnosis": config.DIABETES_CODE, "drug": "metformin", "min_age": config.ADULT_AGE,
    "lab": config.HBA1C_CODE, "compare": "above", "value": config.HBA1C_THRESHOLD, "after_drug": True,
}


def rows(sql, values=()):
    path = config.OUTPUT / "clintrust.db"
    if not path.exists():
        raise FileNotFoundError("No dataset yet. Add one first.")
    with closing(sqlite3.connect(path)) as db:
        return db.execute(sql, values).fetchall()


def new_guard():
    return Guard(pid for (pid,) in rows("SELECT pid FROM patients"))


def cohort(diagnosis="", drug="", min_age=None, lab="", compare="above", value=None, after_drug=False):
    """Patients matching ALL given filters. min_age and after_drug need a drug."""
    parts, args = [], []
    if drug:
        # first = earliest start; MIN(age) = age on that first date
        parts.append("""WITH d AS (SELECT pid, MIN(date) AS first, MIN(age) AS age
                        FROM medications WHERE instr(drug, ?) > 0 GROUP BY pid)""")
        args.append(drug.lower())
    parts.append("SELECT p.pid FROM patients p")
    if drug:
        parts.append("JOIN d ON d.pid = p.pid")
    parts.append("WHERE 1=1")
    if diagnosis:
        parts.append("AND p.pid IN (SELECT pid FROM conditions WHERE code = ?)")
        args.append(diagnosis)
    if drug and min_age is not None:
        parts.append("AND d.age >= ?")
        args.append(min_age)
    if lab:
        test = "SELECT o.pid FROM observations o"
        if drug and after_drug:
            test += " JOIN d ON d.pid = o.pid AND o.date > d.first"
        test += " WHERE o.code = ?"
        args.append(lab)
        if value is not None:
            test += " AND o.value < ?" if compare == "below" else " AND o.value > ?"
            args.append(value)
        parts.append(f"AND p.pid IN ({test})")
    return {pid for (pid,) in rows(" ".join(parts), args)}


def research_cohort():
    return cohort(**OFFICIAL)


def answer(guard, **filters):
    """The count, plus a stress test: what happens when one rule is removed?"""
    result = guard.check(cohort(**filters))
    removals = {
        "No diagnosis rule": ("diagnosis", ""),
        "No age rule": ("min_age", None),
        "Lab at any time (not only after the drug)": ("after_drug", False),
        "Any lab value": ("value", None),
    }
    stress = [
        {"rule": name, **guard.check(cohort(**{**filters, key: empty}))}
        for name, (key, empty) in removals.items()
        if not result["refused"] and filters[key] not in (empty, None, "")
    ]
    return {**result, "stress": stress}


def options():
    """Codes and drugs found in at least MIN_GROUP patients, for input suggestions."""
    def common(table, column):
        sql = f"SELECT {column} FROM {table} GROUP BY {column} HAVING COUNT(DISTINCT pid) >= ? ORDER BY 1"
        return [item for (item,) in rows(sql, (config.MIN_GROUP,))]

    return {"diagnosis": common("conditions", "code"), "drug": common("medications", "drug"),
            "lab": common("observations", "code")}
