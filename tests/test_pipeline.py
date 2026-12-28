import sqlite3

import pytest

from backend import clean, config, pipeline, query
from backend.privacy import Guard
from tests.sample_data import build


@pytest.fixture
def report(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "OUTPUT", tmp_path / "out")
    build(tmp_path / "data")
    return pipeline.run(tmp_path / "data")


def test_research_answer(report):
    assert len(query.research_cohort()) == 20
    assert len(query.cohort(**{**query.OFFICIAL, "after_drug": False})) == 30


def test_bad_rows_are_logged(report):
    reasons = {r["reason"] for r in report["rejections"]}
    assert reasons == {
        "duplicate row", "unknown or rejected patient", "invalid or impossible date",
        "unknown unit for this lab test", "HbA1c value not possible",
    }


def test_no_identifiers_in_database(report):
    with sqlite3.connect(config.OUTPUT / "clintrust.db") as db:
        dump = "\n".join(db.iterdump())
    for secret in ["Person1", "SSN1", "1 Road", "'p1'"]:
        assert secret not in dump


def test_guard_blocks_singling_out(report):
    guard = query.new_guard()
    people = sorted(query.cohort())
    assert guard.check(people[:1])["refused"]
    assert guard.check(people[:-1])["refused"]  # everyone except one
    assert not guard.check(people[:15])["refused"]
    assert guard.check(people[:16])["refused"]  # differs by one


def test_small_group_refused():
    assert Guard(range(100)).check(range(9))["refused"]


def test_generic_name():
    assert clean.generic_name("24 HR Metformin hydrochloride 500 MG Tablet [X]") == "metformin"


def test_missing_folder():
    with pytest.raises(FileNotFoundError):
        pipeline.run("no/such/folder")


def test_custom_query_and_age(report):
    assert len(query.cohort(drug="metformin", min_age=45)) == 0  # aged 44 on first date
    assert len(query.cohort(lab="4548-4", compare="below", value=7)) == 30


def test_upload_name_cannot_escape_folder():
    from typing import get_args

    from backend.api import FileName

    assert set(get_args(FileName)) == {"patients", "conditions", "medications", "observations"}
