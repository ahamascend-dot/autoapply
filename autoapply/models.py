from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import List, Optional

from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    full_name: str = Field(default="Unknown Candidate")
    email: Optional[str] = None
    phone: Optional[str] = None
    headline: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    experience_bullets: List[str] = Field(default_factory=list)
    raw_text: str = ""


class JobPosting(BaseModel):
    source: str
    id: str
    title: str
    company: str
    location: Optional[str] = None
    url: Optional[str] = None
    description: str = ""
    tags: List[str] = Field(default_factory=list)
    posted_at: Optional[datetime] = None
    score: float = 0.0


class TailoredResume(BaseModel):
    job: JobPosting
    document_path: Path
    summary: str
    highlights: List[str]


class PipelineResult(BaseModel):
    run_id: str
    output_dir: Path
    tailored: List[TailoredResume]
    manifest_path: Path


class PipelineRequest(BaseModel):
    desired_role: Optional[str] = None
    locations: List[str] = Field(default_factory=list)
    max_jobs: int = 10
