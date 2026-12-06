"""The agent: Gemini decides which tools to call, our code runs them."""
import json

from google.genai import types
from pydantic import BaseModel

from app import llm, store
from app.config import CHAT_MODEL, MAX_AGENT_STEPS
from app.jobs import Job
from app.schemas import AgentStep, JobMatch, MatchReport
from app.skills import compare_skills, extract_skills

SYSTEM_PROMPT = """You are a career-matching agent. You get a candidate's resume and
must find the best matching jobs from our job database.

Work in steps, using the tools:
1. Call search_jobs 1-3 times, with short queries built from the resume
   (role + main technologies). Try different angles.
2. For every promising job, call get_job and compare_skills.
3. When you have checked enough jobs, stop calling tools and answer with a short note.

Rules:
- Only recommend jobs that exist in the tool results. Never invent jobs.
- Base your judgment on facts from the tools, not on guesses.
"""

FINAL_PROMPT = """Now write the final report as JSON.
Return the best {top_k} jobs, best first. For each job:
- fit_score: 0-100, your overall judgment (skills, seniority, domain).
- reasoning: 2-3 sentences, why it fits and what is missing.
- resume_tips: 2-3 concrete tips to adapt the resume to this job.
  Tips must be honest: suggest highlighting real experience, never inventing it.
summary: one or two sentences about the candidate's overall fit."""

# ---------- tool descriptions that Gemini sees ----------
TOOLS = types.Tool(function_declarations=[
    types.FunctionDeclaration(
        name="search_jobs",
        description="Semantic search over the job database. Returns job ids with similarity scores.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "What to search, e.g. 'junior python backend developer'"},
                "k": {"type": "integer", "description": "How many results, 1-5"},
            },
            "required": ["query"],
        },
    ),
    types.FunctionDeclaration(
        name="get_job",
        description="Get the full details of one job by its id.",
        parameters_json_schema={
            "type": "object",
            "properties": {"job_id": {"type": "string"}},
            "required": ["job_id"],
        },
    ),
    types.FunctionDeclaration(
        name="compare_skills",
        description="Compare the candidate's resume skills with the skills a job requires.",
        parameters_json_schema={
            "type": "object",
            "properties": {"job_id": {"type": "string"}},
            "required": ["job_id"],
        },
    ),
])


# ---------- the structure we ask Gemini to return at the end ----------
class LLMMatch(BaseModel):
    job_id: str
    fit_score: int
    reasoning: str
    resume_tips: list[str]


class LLMReport(BaseModel):
    summary: str
    matches: list[LLMMatch]


def run_tool(name: str, args: dict, jobs: dict[str, Job], resume_skills: set[str]) -> dict:
    """Run the tool Gemini asked for. Errors go back to the model as data, not as crashes."""
    if name == "search_jobs":
        return {"results": store.search(args["query"], int(args.get("k", 3)))}
    job = jobs.get(args.get("job_id", ""))
    if job is None:
        return {"error": f"Unknown job_id. Valid ids: {list(jobs)}"}
    if name == "get_job":
        return {"title": job.title, "company": job.company, "location": job.location,
                "skills": job.skills, "description": job.description}
    if name == "compare_skills":
        return compare_skills(resume_skills, job.skills)
    return {"error": f"Unknown tool {name}"}


def run_agent(resume_text: str, jobs: dict[str, Job], top_k: int = 3) -> MatchReport:
    client = llm.get_client()
    resume_skills = extract_skills(resume_text)
    steps: list[AgentStep] = []

    contents: list[types.Content] = [types.Content(role="user", parts=[types.Part(
        text=f"Candidate resume:\n<resume>\n{resume_text}\n</resume>\n\n"
             f"Skills detected in the resume: {sorted(resume_skills)}"
    )])]
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=[TOOLS],
        # we run the tools ourselves, so we see (and log) every step
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )

    # ---------- the agent loop ----------
    for _ in range(MAX_AGENT_STEPS):
        response = client.models.generate_content(model=CHAT_MODEL, contents=contents, config=config)
        calls = response.function_calls or []
        if not calls:
            break  # the model decided it has enough information
        contents.append(response.candidates[0].content)  # keep the model's turn in the history
        result_parts = []
        for call in calls:
            args = dict(call.args or {})
            result = run_tool(call.name, args, jobs, resume_skills)
            steps.append(AgentStep(tool=call.name, args=args,
                                   result_preview=json.dumps(result, ensure_ascii=False)[:200]))
            result_parts.append(types.Part.from_function_response(name=call.name, response=result))
        contents.append(types.Content(role="user", parts=result_parts))

    # ---------- final answer as structured JSON ----------
    contents.append(types.Content(role="user", parts=[types.Part(text=FINAL_PROMPT.format(top_k=top_k))]))
    final = client.models.generate_content(
        model=CHAT_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=LLMReport,
        ),
    )
    report = LLMReport.model_validate_json(final.text)
    return build_report(report, jobs, resume_skills, steps, top_k)


def build_report(report: LLMReport, jobs: dict[str, Job], resume_skills: set[str],
                 steps: list[AgentStep], top_k: int) -> MatchReport:
    """Combine the LLM's judgment with facts calculated by code."""
    matches = []
    for m in report.matches:
        job = jobs.get(m.job_id)
        if job is None:
            continue  # the model invented an id: drop it
        facts = compare_skills(resume_skills, job.skills)
        matches.append(JobMatch(
            job_id=job.id, title=job.title, company=job.company,
            fit_score=max(0, min(100, m.fit_score)),
            skill_coverage=facts["coverage"],
            matched_skills=facts["matched"], missing_skills=facts["missing"],
            reasoning=m.reasoning, resume_tips=m.resume_tips,
        ))
    matches.sort(key=lambda x: x.fit_score, reverse=True)
    return MatchReport(summary=report.summary, matches=matches[:top_k], steps=steps)