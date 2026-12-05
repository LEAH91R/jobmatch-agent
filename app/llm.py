"""Everything that talks to Gemini lives here."""
from google import genai
from google.genai import types

from app.config import EMBED_MODEL, GEMINI_API_KEY

_client = None


def get_client() -> genai.Client:
    # created on first use, so tests can run without an API key
    global _client
    if _client is None:
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def embed(texts: list[str], task_type: str) -> list[list[float]]:
    """task_type: RETRIEVAL_DOCUMENT for jobs, RETRIEVAL_QUERY for searches."""
    result = get_client().models.embed_content(
        model=EMBED_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(task_type=task_type),
    )
    return [e.values for e in result.embeddings]