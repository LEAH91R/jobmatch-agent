"""Run the agent once from the terminal, without the API or the UI."""
from app import store
from app.agent import run_agent
from app.jobs import load_jobs

RESUME = """Software developer. Python, FastAPI and SQL (Oracle).
Built a RAG application with Gemini embeddings and ChromaDB, and an n8n automation
that summarizes emails. Experience with REST APIs, Agile teams and troubleshooting."""

jobs = load_jobs()
store.build_index(jobs)
report = run_agent(RESUME, jobs, top_k=3)

print("Steps the agent took:")
for s in report.steps:
    print(f"  {s.tool}({s.args})")
print("\nSummary:", report.summary)
for m in report.matches:
    print(f"\n{m.fit_score}/100  {m.title} @ {m.company}")
    print("  matched:", m.matched_skills, " missing:", m.missing_skills)
    print("  why:", m.reasoning)