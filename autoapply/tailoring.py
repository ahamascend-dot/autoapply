from __future__ import annotations

import os
from pathlib import Path
from typing import List, Tuple

from docx import Document

from .config import OPENAI_API_KEY, OPENAI_MODEL
from .models import CandidateProfile, JobPosting, TailoredResume

try:  # pragma: no cover - optional dependency during tests
    from openai import OpenAI
except ImportError:  # pragma: no cover
    OpenAI = None  # type: ignore

_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY and OpenAI else None


PROMPT_TEMPLATE = """You are a career coach. Given the candidate resume and job description, write a 3-sentence professional summary and provide up to 4 bullet point highlights tailored for the role.

Candidate resume:
{resume}

Job description:
{job}

Return JSON with keys summary (string) and highlights (list of strings).
"""


def tailor_resume(profile: CandidateProfile, job: JobPosting, output_path: Path) -> TailoredResume:
    summary, highlights = _generate_content(profile, job)
    doc = Document()
    doc.add_heading(profile.full_name, level=0)
    if profile.email or profile.phone:
        contact_line = " | ".join(filter(None, [profile.email, profile.phone]))
        doc.add_paragraph(contact_line)
    doc.add_paragraph(summary)
    doc.add_heading("Highlights", level=1)
    for bullet in highlights:
        doc.add_paragraph(bullet, style="List Bullet")
    doc.add_heading("Experience", level=1)
    for bullet in profile.experience_bullets[:10]:
        doc.add_paragraph(bullet, style="List Bullet")
    doc.save(output_path)

    return TailoredResume(job=job, document_path=output_path, summary=summary, highlights=highlights)


def _generate_content(profile: CandidateProfile, job: JobPosting) -> Tuple[str, List[str]]:
    if _client:
        prompt = PROMPT_TEMPLATE.format(resume=profile.raw_text[:8000], job=job.description[:8000])
        try:
            response = _client.responses.create(
                model=OPENAI_MODEL,
                input=prompt,
                response_format={"type": "json_object"},
            )
            content = response.output[0].content[0].text  # type: ignore[attr-defined]
            import json

            data = json.loads(content)
            summary = data.get("summary") or _fallback_summary(profile, job)
            highlights = data.get("highlights") or _fallback_highlights(profile, job)
            return summary, highlights
        except Exception:  # pragma: no cover
            pass
    # fallback
    return _fallback_summary(profile, job), _fallback_highlights(profile, job)


def _fallback_summary(profile: CandidateProfile, job: JobPosting) -> str:
    headline = profile.headline or profile.summary or "seasoned professional"
    return (
        f"{profile.full_name} is a {headline} targeting {job.title} at {job.company}. "
        f"Core skills: {', '.join(profile.skills[:6])}."
    )


def _fallback_highlights(profile: CandidateProfile, job: JobPosting) -> List[str]:
    keywords = set(word.lower() for word in (job.tags or []) + job.title.split())
    highlights = []
    for bullet in profile.experience_bullets:
        score = sum(1 for word in bullet.lower().split() if word in keywords)
        if score:
            highlights.append(bullet)
        if len(highlights) >= 4:
            break
    if not highlights:
        highlights = [f"Delivered impact relevant to {job.title} by leveraging {', '.join(profile.skills[:3])}."]
    return highlights
