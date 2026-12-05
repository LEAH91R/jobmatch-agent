"""Load job descriptions from data/jobs/*.md files."""
from dataclasses import dataclass, field
from pathlib import Path

from app.config import JOBS_DIR


@dataclass
class Job:
    id: str            # file name without .md, e.g. "backend-python-cloudnest"
    title: str
    company: str
    location: str
    skills: list[str] = field(default_factory=list)
    description: str = ""


def parse_job(job_id: str, raw: str) -> Job:
    """A job file has 'key: value' lines, then a '---' line, then free text."""
    header, _, body = raw.partition("---")
    meta = {}
    for line in header.strip().splitlines():
        key, _, value = line.partition(":")
        meta[key.strip().lower()] = value.strip()
    skills = [s.strip().lower() for s in meta.get("skills", "").split(",") if s.strip()]
    return Job(
        id=job_id,
        title=meta.get("title", job_id),
        company=meta.get("company", ""),
        location=meta.get("location", ""),
        skills=skills,
        description=body.strip(),
    )


def load_jobs(folder: Path = JOBS_DIR) -> dict[str, Job]:
    jobs = {}
    for path in sorted(folder.glob("*.md")):
        jobs[path.stem] = parse_job(path.stem, path.read_text(encoding="utf-8"))
    return jobs