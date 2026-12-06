from pydantic import BaseModel, Field


class MatchRequest(BaseModel):
    resume_text: str = Field(min_length=50, description="The full text of the resume")
    top_k: int = Field(default=3, ge=1, le=5)


class JobMatch(BaseModel):
    job_id: str
    title: str
    company: str
    fit_score: int = Field(description="0-100, the agent's overall judgment")
    skill_coverage: int = 0          # 0-100, calculated by code, not by the LLM
    matched_skills: list[str] = []
    missing_skills: list[str] = []
    reasoning: str
    resume_tips: list[str]


class AgentStep(BaseModel):
    tool: str
    args: dict
    result_preview: str


class MatchReport(BaseModel):
    summary: str
    matches: list[JobMatch]
    steps: list[AgentStep] = []


class JobSummary(BaseModel):
    id: str
    title: str
    company: str
    location: str
    skills: list[str]