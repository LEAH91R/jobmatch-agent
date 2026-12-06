# JobMatch Agent

![CI](https://github.com/LEAH91R/jobmatch-agent/actions/workflows/ci.yml/badge.svg)

An AI agent that reads a resume, searches a job database with **RAG**, and explains
which jobs fit best, what skills are missing, and how to adapt the resume.

![Results screen](docs/screenshots/results.png)

<details><summary>How the agent worked</summary>

![Agent steps](docs/screenshots/agent-steps.png)

</details>

## Features
- **Semantic job search (RAG):** job descriptions are embedded with Gemini and stored in ChromaDB.
- **Tool-calling agent:** Gemini decides which tools to call (`search_jobs`, `get_job`, `compare_skills`) and in what order.
- **Facts from code, judgment from the LLM:** matched / missing skills are calculated by deterministic Python code, so the model cannot invent them. Job ids the model invents are dropped.
- **Transparent:** the UI shows every tool call the agent made.
- **PDF upload**, REST API with Swagger docs, React UI, tests and CI.

## Architecture
```mermaid
flowchart LR
    UI[React UI] -->|/api/match| API[FastAPI]
    API --> Agent[Agent loop]
    Agent <-->|function calling| Gemini[Gemini LLM]
    Agent --> T1[search_jobs] --> Chroma[(ChromaDB vectors)]
    Agent --> T2[get_job] --> Jobs[(data/jobs/*.md)]
    Agent --> T3[compare_skills] --> Skills[skills.py]
```

## Tech stack
Python 3.12, FastAPI, Google Gemini (`google-genai`), ChromaDB, Pydantic, pytest,
React + TypeScript + Vite, GitHub Actions.

## Run locally
```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                               # then put your Gemini API key in .env
uvicorn app.main:app --reload                      # API on http://localhost:8000/docs
cd ui && npm install && npm run dev                # UI on http://localhost:5173
```

## Tests
```bash
pytest -v
```
The tests replace Gemini with fakes, so they run without an API key (also in CI).

## API
| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/jobs` | List all jobs |
| POST | `/api/resume/parse` | Upload a PDF, get its text |
| POST | `/api/match` | Run the agent on a resume |

## What I learned
- Designing an agent loop with function calling, and keeping the model grounded in tool results.
- Splitting work between the LLM (judgment) and code (facts) to prevent hallucinations.
- Building a RAG index with embeddings and a vector database.
- Testing AI code by faking the model, and running the tests in CI.

## Next steps
- Load real job posts from a job board API.
- Add an evaluation set to measure match quality.
- Package the app with Docker.
