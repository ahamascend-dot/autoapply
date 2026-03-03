from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

from docx import Document
from pypdf import PdfReader

from .models import CandidateProfile

STOPWORDS = {
    "and",
    "or",
    "the",
    "a",
    "an",
    "for",
    "with",
    "to",
    "in",
    "of",
    "on",
    "at",
}


def extract_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".pdf"}:
        reader = PdfReader(str(path))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        return text
    if suffix in {".docx"}:
        doc = Document(str(path))
        return "\n".join(p.text for p in doc.paragraphs)
    # fallback plain text
    return path.read_text(encoding="utf-8")


def parse_profile(text: str) -> CandidateProfile:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    full_name = lines[0] if lines else "Unknown Candidate"
    email = _search_regex(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    phone = _search_regex(r"(\+?\d[\d\s().-]{7,})", text)
    skills = _extract_skills(text)
    bullets = [line for line in lines if line.startswith("-") or line.startswith("•")]
    summary = " ".join(lines[1:4]) if len(lines) > 3 else None

    return CandidateProfile(
        full_name=full_name,
        email=email,
        phone=phone,
        summary=summary,
        skills=skills,
        experience_bullets=bullets,
        raw_text=text,
    )


def _search_regex(pattern: str, text: str) -> Optional[str]:
    match = re.search(pattern, text)
    return match.group(0) if match else None


def _extract_skills(text: str) -> list[str]:
    words = re.findall(r"[A-Za-z]{3,}", text)
    counts: dict[str, int] = {}
    for word in words:
        word_l = word.lower()
        if word_l in STOPWORDS:
            continue
        counts[word_l] = counts.get(word_l, 0) + 1
    top = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:30]
    return [w for w, _ in top]
