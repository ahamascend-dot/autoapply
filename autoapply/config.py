import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STORAGE_DIR = BASE_DIR / "runs"
STORAGE_DIR.mkdir(exist_ok=True)

OPENAI_MODEL = os.getenv("AUTOAPPLY_MODEL", "gpt-4o-mini")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

REMOTEOK_ENDPOINT = "https://remoteok.com/api"
DEFAULT_MAX_JOBS = int(os.getenv("AUTOAPPLY_MAX_JOBS", 20))
