from app.jobs import parse_job
from app.skills import compare_skills, extract_skills


def test_extract_finds_aliases():
    text = "Built REST services with FastAPI and PostgreSQL, deployed with GitHub Actions."
    skills = extract_skills(text)
    assert {"fastapi", "sql", "ci/cd", "git"} <= skills


def test_extract_handles_symbols():
    assert "c#" in extract_skills("5 years of C# and ASP.NET")
    assert "node.js" in extract_skills("Backend in Node.js")


def test_extract_ignores_partial_words():
    # "java" must not be found inside "javascript"
    assert "java" not in extract_skills("I love JavaScript")


def test_compare_skills():
    result = compare_skills({"python", "sql"}, ["python", "sql", "docker", "git"])
    assert result["matched"] == ["python", "sql"]
    assert result["missing"] == ["docker", "git"]
    assert result["coverage"] == 50


def test_parse_job():
    raw = "title: Dev\ncompany: Acme\nlocation: TLV\nskills: Python, SQL\n---\nSome text"
    job = parse_job("dev-acme", raw)
    assert job.title == "Dev"
    assert job.skills == ["python", "sql"]
    assert job.description == "Some text"
    

def test_extract_handles_plurals():
    assert "rest api" in extract_skills("Built REST APIs and unit tests")