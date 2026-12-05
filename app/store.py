"""The RAG part: job descriptions -> vectors in ChromaDB -> semantic search."""
import chromadb

from app import llm
from app.config import CHROMA_DIR
from app.jobs import Job

COLLECTION = "jobs"


def _collection():
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection(
        name=COLLECTION,
        embedding_function=None,          # we create the vectors ourselves with Gemini
        metadata={"hnsw:space": "cosine"},
    )


def job_to_text(job: Job) -> str:
    return (
        f"{job.title} at {job.company} ({job.location})\n"
        f"Skills: {', '.join(job.skills)}\n\n{job.description}"
    )


def build_index(jobs: dict[str, Job]) -> int:
    """Embed all jobs and save them. Skips the work if the index is already up to date."""
    col = _collection()
    existing = set(col.get()["ids"])
    if existing == set(jobs):
        return 0
    if existing:
        col.delete(ids=list(existing))
    ids = list(jobs)
    texts = [job_to_text(jobs[i]) for i in ids]
    vectors = llm.embed(texts, task_type="RETRIEVAL_DOCUMENT")
    col.add(ids=ids, embeddings=vectors, documents=texts)
    return len(ids)


def search(query: str, k: int = 3) -> list[dict]:
    col = _collection()
    k = max(1, min(k, col.count()))
    vector = llm.embed([query], task_type="RETRIEVAL_QUERY")[0]
    res = col.query(query_embeddings=[vector], n_results=k)
    return [
        {"job_id": job_id, "similarity": round(1 - dist, 3)}  # cosine distance -> similarity
        for job_id, dist in zip(res["ids"][0], res["distances"][0])
    ]