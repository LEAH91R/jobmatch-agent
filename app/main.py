from contextlib import asynccontextmanager
from io import BytesIO

from fastapi import FastAPI, HTTPException, UploadFile
from pypdf import PdfReader

from app import agent, store
from app.jobs import load_jobs
from app.schemas import JobSummary, MatchReport, MatchRequest

JOBS = load_jobs()


@asynccontextmanager
async def lifespan(app: FastAPI):
    added = store.build_index(JOBS)  # embeds the jobs once; later runs reuse the saved index
    print(f"Index ready ({added} jobs embedded now, {len(JOBS)} total)")
    yield


app = FastAPI(title="JobMatch Agent", version="1.0.0", lifespan=lifespan)


@app.get("/api/health")
def health():
    return {"status": "ok", "jobs": len(JOBS)}


@app.get("/api/jobs", response_model=list[JobSummary])
def list_jobs():
    return [JobSummary(id=j.id, title=j.title, company=j.company,
                       location=j.location, skills=j.skills) for j in JOBS.values()]


@app.post("/api/resume/parse")
async def parse_resume(file: UploadFile):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file")
    reader = PdfReader(BytesIO(await file.read()))
    text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    if not text:
        raise HTTPException(status_code=422, detail="No text found in the PDF")
    return {"text": text}


@app.post("/api/match", response_model=MatchReport)
def match(req: MatchRequest):
    try:
        return agent.run_agent(req.resume_text, JOBS, req.top_k)
    except Exception as e:  # e.g. rate limit or bad API key
        raise HTTPException(status_code=502, detail=f"Agent failed: {e}")