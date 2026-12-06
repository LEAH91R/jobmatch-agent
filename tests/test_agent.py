from app.agent import LLMMatch, LLMReport, build_report
from app.jobs import load_jobs

JOBS = load_jobs()


def test_build_report_drops_invented_jobs_and_uses_real_skills():
    llm_report = LLMReport(summary="s", matches=[
        LLMMatch(job_id="backend-python-cloudnest", fit_score=150, reasoning="r", resume_tips=["t"]),
        LLMMatch(job_id="job-that-does-not-exist", fit_score=99, reasoning="r", resume_tips=["t"]),
    ])
    report = build_report(llm_report, JOBS, {"python", "sql"}, steps=[], top_k=3)
    assert len(report.matches) == 1                 # the invented job was removed
    m = report.matches[0]
    assert m.fit_score == 100                       # clamped to 0-100
    assert m.matched_skills == ["python", "sql"]    # calculated by code, not by the LLM
    assert "docker" in m.missing_skills