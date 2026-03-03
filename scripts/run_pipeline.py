from __future__ import annotations

import argparse
from pathlib import Path

from autoapply.generator import Pipeline
from autoapply.models import PipelineRequest


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run autoapply pipeline")
    parser.add_argument("--resume", required=True, help="Path to candidate resume PDF/DOCX")
    parser.add_argument("--role", dest="role", help="Desired role keyword", default=None)
    parser.add_argument("--max-jobs", dest="max_jobs", type=int, default=10)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    resume_path = Path(args.resume)
    request = PipelineRequest(desired_role=args.role, max_jobs=args.max_jobs)
    pipeline = Pipeline(request)
    result = pipeline.run(resume_path)
    print(f"Run ID: {result.run_id}")
    print(f"Output dir: {result.output_dir}")
    print(f"Manifest: {result.manifest_path}")
    for tailored in result.tailored:
        print(f"- {tailored.job.company}: {tailored.document_path.name}")


if __name__ == "__main__":
    main()
