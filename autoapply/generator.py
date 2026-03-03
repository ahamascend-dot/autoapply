from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Iterable, List

from tqdm import tqdm

from .config import DEFAULT_MAX_JOBS, STORAGE_DIR
from .job_sources import fetch_remoteok_jobs
from .models import CandidateProfile, PipelineRequest, PipelineResult, TailoredResume
from .resume_parser import extract_text, parse_profile
from .tailoring import tailor_resume


class Pipeline:
    def __init__(self, request: PipelineRequest):
        self.request = request
        self.run_id = uuid.uuid4().hex[:12]
        self.run_dir = STORAGE_DIR / self.run_id
        self.run_dir.mkdir(parents=True, exist_ok=True)

    def run(self, resume_path: Path) -> PipelineResult:
        resume_text = extract_text(resume_path)
        profile = parse_profile(resume_text)
        jobs = fetch_remoteok_jobs(
            keywords=self._keywords(profile),
            max_jobs=self.request.max_jobs or DEFAULT_MAX_JOBS,
        )
        tailored: List[TailoredResume] = []
        for job in tqdm(jobs, desc="Tailoring resumes"):
            doc_path = self.run_dir / f"{job.company}-{job.title}.docx"
            tailored.append(tailor_resume(profile, job, doc_path))

        manifest_path = self._write_manifest(tailored)
        return PipelineResult(
            run_id=self.run_id,
            output_dir=self.run_dir,
            tailored=tailored,
            manifest_path=manifest_path,
        )

    def _write_manifest(self, tailored: Iterable[TailoredResume]) -> Path:
        payload = [
            {
                "job": job.job.model_dump(mode="json"),
                "file": str(job.document_path.name),
                "summary": job.summary,
            }
            for job in tailored
        ]
        manifest_path = self.run_dir / "manifest.json"
        manifest_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return manifest_path

    def _keywords(self, profile: CandidateProfile) -> List[str]:
        if self.request.desired_role:
            return list({*profile.skills[:15], *self.request.desired_role.split()})
        return profile.skills[:20]
