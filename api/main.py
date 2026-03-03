from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from autoapply.generator import Pipeline
from autoapply.models import PipelineRequest

app = FastAPI(title="autoapply", version="0.1.0")


@app.post("/pipeline/run")
async def run_pipeline(
    resume: UploadFile = File(...),
    desired_role: str | None = Form(default=None),
    locations: List[str] | None = Form(default=None),
    max_jobs: int = Form(default=10),
):
    tmp_dir = Path(tempfile.gettempdir())
    tmp_path = tmp_dir / resume.filename
    with tmp_path.open("wb") as buffer:
        shutil.copyfileobj(resume.file, buffer)

    request = PipelineRequest(desired_role=desired_role, locations=locations or [], max_jobs=max_jobs)
    pipeline = Pipeline(request)
    try:
        result = pipeline.run(tmp_path)
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    zip_path = result.output_dir.parent / f"{result.run_id}.zip"
    shutil.make_archive(str(result.output_dir), "zip", result.output_dir)

    return {
        "run_id": result.run_id,
        "manifest": str(result.manifest_path),
        "zip_file": str(zip_path),
        "jobs": [job.job.model_dump() for job in result.tailored],
    }


@app.get("/pipeline/download/{run_id}")
async def download_bundle(run_id: str):
    zip_path = Path("runs") / f"{run_id}.zip"
    if not zip_path.exists():
        raise HTTPException(status_code=404, detail="Bundle not found")
    return FileResponse(zip_path)
