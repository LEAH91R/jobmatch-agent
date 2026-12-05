import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # reads the .env file into environment variables

ROOT = Path(__file__).resolve().parent.parent
JOBS_DIR = Path(os.getenv("JOBS_DIR", ROOT / "data" / "jobs"))
CHROMA_DIR = Path(os.getenv("CHROMA_DIR", ROOT / "data" / "chroma"))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gemini-3.6-flash")
EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001")

MAX_AGENT_STEPS = int(os.getenv("MAX_AGENT_STEPS", "8"))