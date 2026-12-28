"""FastAPI app. Returns aggregates only."""
import json
import shutil
from functools import lru_cache
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from . import config, pipeline, query

app = FastAPI(title="ClinTrust")
CODE = r"^[0-9\-]*$"
FileName = Literal["patients", "conditions", "medications", "observations"]


@lru_cache
def guard():
    """One Guard per dataset, so it remembers earlier answers."""
    return query.new_guard()


def uploads():
    return config.OUTPUT / "uploads"


@app.exception_handler(FileNotFoundError)
def not_ready(request, error):
    return JSONResponse({"detail": str(error)}, status_code=404)


@app.put("/api/upload/{name}")
async def upload(name: FileName, request: Request):
    """Save one CSV, streamed in pieces so large files fit in memory."""
    uploads().mkdir(parents=True, exist_ok=True)
    with open(uploads() / f"{name}.csv", "wb") as file:
        async for piece in request.stream():
            file.write(piece)
    return {"saved": name}


@app.post("/api/process")
def process():
    try:
        report = pipeline.run(uploads())
    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(400, str(error))
    finally:
        shutil.rmtree(uploads(), ignore_errors=True)  # raw data holds real identifiers
    guard.cache_clear()
    return report


@app.get("/api/report")
def report():
    path = config.OUTPUT / "report.json"
    if not path.exists():
        raise FileNotFoundError("No dataset yet. Add one first.")
    return json.loads(path.read_text())


@app.get("/api/options")
def options():
    return query.options()


@app.get("/api/query")
def ask(
    diagnosis: str = Query("", pattern=CODE, max_length=20),
    drug: str = Query("", pattern=r"^[A-Za-z \-/]*$", max_length=60),
    min_age: Optional[int] = Query(None, ge=0, le=120),
    lab: str = Query("", pattern=CODE, max_length=20),
    compare: Literal["above", "below"] = "above",
    value: Optional[float] = Query(None, allow_inf_nan=False),
    after_drug: bool = False,
):
    if value is not None and not lab:
        raise HTTPException(422, "A lab value needs a lab code.")
    if (min_age is not None or after_drug) and not drug:
        raise HTTPException(422, "Age and 'after first drug date' need a drug.")
    if after_drug and not lab:
        raise HTTPException(422, "'After first drug date' needs a lab code.")
    return query.answer(guard(), diagnosis=diagnosis, drug=drug.strip(), min_age=min_age, lab=lab,
                        compare=compare, value=value, after_drug=after_drug)


dist = config.ROOT / "frontend" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True))
