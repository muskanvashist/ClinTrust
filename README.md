# ClinTrust
Cleans four clinical CSV files, pseudonymizes patients and answers aggregate queries.

## Setup (Python 3.11+, Node 18+)
    pip install -r requirements.txt
    cd frontend && npm install && npm run build && cd ..   # optional: a built copy is included

## Run
    python run.py
Open http://127.0.0.1:8000, choose Add dataset, and select the four CSV files.

One-command pipeline on a folder: `python run.py --data <folder>` (add `--serve` to open the website).
Uploaded raw files are deleted after processing.

    python inspect_data.py <folder>   # check column names first
    python -m pytest                  # tests
    python demo_bad_inputs.py         # bad-input demo

Different column names? Edit the right-hand values in `config/columns.json`.

## Files
| File | Job |
|---|---|
| backend/config.py | codes, thresholds, unit conversions |
| backend/ingest.py | chunked reading, duplicates, reject log |
| backend/clean.py | cleaning rules per file |
| backend/privacy.py | HMAC IDs, date shift, query guard |
| backend/pipeline.py | builds SQLite and report |
| backend/query.py | flexible query, stress test |
| backend/api.py | API routes |
| frontend/src | React dashboard |

Outputs (in `output/`, never submit): database, report.json, rejected_rows.csv, secret.key.

## Rules and why
- Exact duplicate full rows removed (same event recorded twice).
- Dates: calendar date as written, then shifted per patient. No timezone conversion.
- Impossible, future or pre-birth dates rejected. Bad STOP date is cleared, row kept.
- Blank STOP kept (ongoing). Blank code, value or drug name rejected.
- Known units converted; other minority units rejected. HbA1c must be in % and 2-25.
- Lab text values are not stored (they may identify people).
- Age is calculated before shifting, so leap days cannot change the answer.

## Judge questions
- **Why HMAC, not plain SHA?** Without the key, nobody can hash guessed IDs to match them.
- **Why is it not anonymous?** Rare combinations of facts can still identify someone.
- **Why refuse a count of 40?** It differed from an earlier answer by 1-9 patients.
- **Why the stress test?** Sensitivity analysis: it shows which rules the answer depends on.
- **Add a filter live?** One `if` in `cohort`, one parameter in `api.py`, one field in `Ask.jsx`.

## Status
Done: pipeline, research query, privacy, guard, bad-input tests, dashboard, upload, date shift.
To do: run on the real data, verify the answer, record the demo, finish the AI log.
