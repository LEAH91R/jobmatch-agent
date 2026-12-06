"""Deterministic skill matching. No AI here: plain, testable code."""
import re

# canonical skill -> other ways people write it
SKILL_ALIASES: dict[str, list[str]] = {
    "python": [],
    "java": [],
    "c#": [".net", "dotnet", "asp.net"],
    "javascript": ["js"],
    "typescript": ["ts"],
    "react": ["react.js", "reactjs"],
    "angular": [],
    "node.js": ["nodejs", "node"],
    "fastapi": [],
    "flask": [],
    "sql": ["mysql", "postgresql", "postgres", "sql server"],
    "oracle": [],
    "mongodb": ["mongo"],
    "rest api": ["restful", "web services", "web api"],
    "docker": [],
    "kubernetes": ["k8s"],
    "git": ["github", "gitlab"],
    "linux": [],
    "aws": ["amazon web services"],
    "azure": [],
    "ci/cd": ["github actions", "jenkins"],
    "llm": ["large language models", "gpt", "gemini", "claude"],
    "rag": ["retrieval augmented generation", "retrieval-augmented generation"],
    "ai agents": ["ai agent", "agentic", "agent"],
    "prompt engineering": ["prompting"],
    "vector database": ["chromadb", "chroma", "pinecone", "vector db"],
    "n8n": [],
    "unit testing": ["pytest", "unit tests", "jest"],
    "agile": ["scrum"],
}


def _pattern(term: str) -> re.Pattern:
    # word boundaries that also work for terms like "c#" and "node.js"
            return re.compile(r"(?<![\w#])" + re.escape(term) + r"s?(?![\w#])", re.IGNORECASE)


_PATTERNS = {
    skill: [_pattern(t) for t in [skill, *aliases]]
    for skill, aliases in SKILL_ALIASES.items()
}


def extract_skills(text: str) -> set[str]:
    """Return the canonical skills mentioned in a text."""
    return {skill for skill, pats in _PATTERNS.items() if any(p.search(text) for p in pats)}


def compare_skills(resume_skills: set[str], job_skills: list[str]) -> dict:
    """How many of the job's required skills appear in the resume."""
    required = [s.lower() for s in job_skills]
    matched = [s for s in required if s in resume_skills]
    missing = [s for s in required if s not in resume_skills]
    coverage = round(100 * len(matched) / len(required)) if required else 0
    return {"matched": matched, "missing": missing, "coverage": coverage}