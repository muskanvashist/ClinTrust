"""Builds a small made-up data folder, including bad rows."""
import csv
from pathlib import Path

HEADERS = {
    "patients": "Id BIRTHDATE FIRST LAST ADDRESS SSN DRIVERS PASSPORT",
    "conditions": "START STOP PATIENT CODE",
    "medications": "START STOP PATIENT DESCRIPTION",
    "observations": "DATE PATIENT CODE VALUE UNITS",
}
METFORMIN = "24 HR Metformin hydrochloride 500 MG Extended Release Oral Tablet"


def build(folder):
    rows = {name: [] for name in HEADERS}
    for i in range(30):
        pid = f"p{i}"
        rows["patients"].append([pid, "1970-03-01", "Test", f"Person{i}", f"{i} Road", f"SSN{i}", "", ""])
        rows["conditions"].append(["2010-01-01", "", pid, "44054006"])
        rows["medications"].append(["2015-02-28T10:00:00Z", "", pid, METFORMIN])
        # first 20 qualify (later day); the last 10 are same day only
        day = "2016-01-01" if i < 20 else "2015-02-28"
        rows["observations"].append([f"{day}T09:00:00Z", pid, "4548-4", "6.5", "%"])

    # Bad inputs
    rows["observations"] += [
        ["2016-05-01", "p1", "4548-4", "48", "mmol/mol"],  # other unit: converted
        ["2016-05-02", "p1", "4548-4", "7", "bananas"],    # unknown unit
        ["2023-02-30", "p2", "4548-4", "7", "%"],          # impossible date
        ["2016-01-01", "ghost", "4548-4", "7", "%"],       # unknown patient
        ["2016-05-03", "p3", "4548-4", "900", "%"],        # impossible value
    ]
    rows["observations"].append(rows["observations"][0])   # duplicate

    Path(folder).mkdir(parents=True, exist_ok=True)
    for name, header in HEADERS.items():
        with open(Path(folder) / f"{name}.csv", "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(header.split())
            writer.writerows(rows[name])
