"""Cleaning rules for each file."""
import re

import pandas as pd

from . import config, privacy
from .ingest import read_file

DOSE = re.compile(r"([a-z][a-z \-']*?)\s+[\d.]+\s*(?:mg|mcg|ml|g|unt|meq)\b")
SALTS = re.compile(r"\s+(hydrochloride|hcl|bitartrate|succinate|tartrate|maleate|besylate)\b")


def generic_name(description):
    """'24 HR Metformin hydrochloride 500 MG Tablet [Brand]' -> 'metformin'."""
    text = re.sub(r"\[.*?\]|\b\d+\s*hr\b|\bactuat\b", " ", description.lower())
    names = [SALTS.sub("", n).strip() for n in DOSE.findall(text)]
    return " / ".join(sorted(set(filter(None, names)))) or " ".join(text.split())


def parse_dates(text):
    """Take the calendar date as written (YYYY-MM-DD, optionally with a time)."""
    day = text.str.extract(r"^(\d{4}[-/]\d{2}[-/]\d{2})(?:$|[T ])")[0].str.replace("/", "-")
    return pd.to_datetime(day, format="%Y-%m-%d", errors="coerce")


def age_on(day, birth):
    """Full years on that day. Worked out BEFORE date shifting (leap days matter)."""
    early = (day.dt.month * 100 + day.dt.day) < (birth.dt.month * 100 + birth.dt.day)
    return day.dt.year - birth.dt.year - early.astype(int)


def clean_patients(folder, key, log):
    rows = pd.concat(read_file(folder, "patients", log))
    rows = log.reject("patients", rows, rows.Id == "", "blank patient ID")
    rows["birth"] = parse_dates(rows.BIRTHDATE)
    bad = rows.birth.isna() | (rows.birth > pd.Timestamp.today())
    rows = log.reject("patients", rows, bad, "invalid birth date")
    rows = log.reject("patients", rows, rows.Id.duplicated(), "repeated patient ID")

    rows["pid"] = [privacy.fake_id(key, "patient", v) for v in rows.Id]
    rows["shift"] = [privacy.shift_days(key, v) for v in rows.Id]
    rows["name_id"] = [privacy.fake_id(key, "name", f"{f} {l}".strip()) for f, l in zip(rows.FIRST, rows.LAST)]
    for column in ["ADDRESS", "SSN", "DRIVERS", "PASSPORT"]:
        kind = column.lower()
        rows[f"{kind}_id"] = [privacy.fake_id(key, kind, v) for v in rows[column]]
    log.change("identifiers replaced with made-up IDs (patients)", len(rows))
    return rows.set_index("Id")


def link(name, rows, patients, date_column, log):
    """Shared rules: known patient, valid date, valid order, shifted dates."""
    rows = log.reject(name, rows, ~rows.PATIENT.isin(patients.index), "unknown or rejected patient")
    start = parse_dates(rows[date_column])
    birth = rows.PATIENT.map(patients.birth)
    bad = start.isna() | (start < birth) | (start > pd.Timestamp.today())
    rows = log.reject(name, rows, bad, "invalid or impossible date")
    days = rows.PATIENT.map(patients["shift"])
    out = pd.DataFrame({"pid": rows.PATIENT.map(patients.pid), "date": privacy.shift(start[~bad], days)})
    if "STOP" in rows:
        stop = parse_dates(rows.STOP)
        wrong = (rows.STOP != "") & (stop.isna() | (stop < start[~bad]))
        log.change(f"{name}: invalid stop date cleared", wrong.sum())
        log.change(f"{name}: blank stop date kept (ongoing)", (rows.STOP == "").sum())
        out["stop"] = privacy.shift(stop.mask(wrong), days)
    log.change(f"{name}: dates normalized and shifted", len(out))
    return rows, out


def clean_conditions(folder, patients, log):
    parts = []
    for chunk in read_file(folder, "conditions", log):
        chunk = log.reject("conditions", chunk, chunk.CODE == "", "blank code")
        rows, out = link("conditions", chunk, patients, "START", log)
        parts.append(out.assign(code=rows.CODE))
    return pd.concat(parts)


def clean_medications(folder, patients, log):
    parts, names = [], {}
    for chunk in read_file(folder, "medications", log):
        chunk = log.reject("medications", chunk, chunk.DESCRIPTION == "", "blank drug name")
        rows, out = link("medications", chunk, patients, "START", log)
        for text in rows.DESCRIPTION.unique():
            names.setdefault(text, generic_name(text))
        age = age_on(parse_dates(rows.START), rows.PATIENT.map(patients.birth))
        parts.append(out.assign(drug=rows.DESCRIPTION.map(names), age=age))
        log.change("drug names made generic", len(rows))
    return pd.concat(parts)


def clean_observations(folder, patients, log):
    parts = []
    for chunk in read_file(folder, "observations", log):
        blank = (chunk.CODE == "") | (chunk.VALUE == "")
        chunk = log.reject("observations", chunk, blank, "blank code or value")
        rows, out = link("observations", chunk, patients, "DATE", log)
        value = pd.to_numeric(rows.VALUE, errors="coerce")
        log.change("observations: text value not stored", value.isna().sum())
        parts.append(out.assign(code=rows.CODE, value=value, unit=rows.UNITS))
    return standardize_units(pd.concat(parts), log)


def standardize_units(rows, log):
    """One unit per lab test: convert known units, reject unknown ones."""
    for (code, unit), (target, convert) in config.UNIT_CONVERSIONS.items():
        mask = (rows.code == code) & (rows.unit == unit) & rows.value.notna()
        rows.loc[mask, "value"] = convert(rows.loc[mask, "value"])
        rows.loc[mask, "unit"] = target
        log.change(f"lab {code}: {unit} converted to {target}", mask.sum())

    numeric = rows[rows.value.notna()]
    usual = numeric.groupby("code").unit.agg(lambda u: u.mode().iat[0]).to_dict()
    usual[config.HBA1C_CODE] = "%"
    wrong = rows.value.notna() & (rows.unit != rows.code.map(usual))
    rows = log.reject("observations", rows, wrong, "unknown unit for this lab test")

    hba1c = rows.code == config.HBA1C_CODE
    impossible = hba1c & ~rows.value.between(2, 25)
    return log.reject("observations", rows, impossible, "HbA1c value not possible")
