from fastapi.testclient import TestClient

from app import main
from app.schemas import JobMatch, MatchReport

# no "with" block: the startup (which calls Gemini) does not run in tests
client = TestClient(main.app)

RESUME = "Software developer with 3 years of Python, SQL and FastAPI. Built a RAG app with Gemini."


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["jobs"] == len(main.JOBS)


def test_list_jobs():
    r = client.get("/api/jobs")
    assert r.status_code == 200
    assert len(r.json()) >= 5


def test_match_rejects_short_resume():
    r = client.post("/api/match", json={"resume_text": "too short"})
    assert r.status_code == 422


def test_match_returns_report(monkeypatch):
    fake = MatchReport(summary="Good fit", matches=[JobMatch(
        job_id="backend-python-cloudnest", title="Dev", company="CloudNest",
        fit_score=80, reasoning="Strong Python", resume_tips=["Add tests"],
    )])
    # replace the real agent (which calls Gemini) with a fake one
    monkeypatch.setattr(main.agent, "run_agent", lambda text, jobs, k: fake)
    r = client.post("/api/match", json={"resume_text": RESUME, "top_k": 1})
    assert r.status_code == 200
    assert r.json()["matches"][0]["fit_score"] == 80


def test_parse_rejects_non_pdf():
    r = client.post("/api/resume/parse", files={"file": ("cv.txt", b"hello", "text/plain")})
    assert r.status_code == 400