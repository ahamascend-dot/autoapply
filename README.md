# autoapply

An end-to-end pipeline that ingests a candidate's resume once, scrapes suitable job postings automatically, and generates tailored resume variants for each role in under two minutes.

## Features

- **Resume ingestion** – upload PDF/DOCX; text is extracted and structured into a candidate profile automatically.
- **Automatic job discovery** – leverages RemoteOK (and pluggable sources) to pull fresh job links using keywords inferred from the resume.
- **Tailored resume writer** – reorders/rewrites bullet points per job using either OpenAI (if `OPENAI_API_KEY` is set) or rule-based fallbacks.
- **Batch output** – produces DOCX files (one per job) plus a manifest JSON and zipped bundle for rapid review/send.
- **API + CLI** – FastAPI service for UI integration and a CLI (`autoapply-pipeline`) for quick testing.

## Quick start

```bash
cd autoapply
python -m venv .venv
. .venv/Scripts/activate  # Windows
pip install -e .
export OPENAI_API_KEY=sk-your-key
python scripts/run_pipeline.py --resume sample-resume.pdf --role "Product Manager" --max-jobs 10
```

Outputs land in `./runs/<timestamp>/`.

## API server

```bash
uvicorn api.main:app --reload --port 8700
```

Then `POST /pipeline/run` with `multipart/form-data` (`resume`, `desired_role`, optional `locations[]`). The response delivers a download URL + manifest.

## TODO

- Add additional job sources (LinkedIn CSV import, Greenhouse RSS).
- Build minimal React UI.
- Persist user sessions + analytics.
