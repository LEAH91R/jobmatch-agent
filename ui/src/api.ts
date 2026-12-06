export type JobMatch = {
  job_id: string
  title: string
  company: string
  fit_score: number
  skill_coverage: number
  matched_skills: string[]
  missing_skills: string[]
  reasoning: string
  resume_tips: string[]
}

export type AgentStep = { tool: string; args: Record<string, unknown>; result_preview: string }

export type MatchReport = { summary: string; matches: JobMatch[]; steps: AgentStep[] }

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(typeof body.detail === 'string' ? body.detail : `Error ${res.status}`)
  }
  return res.json()
}

export async function matchResume(resumeText: string, topK: number): Promise<MatchReport> {
  const res = await fetch('/api/match', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ resume_text: resumeText, top_k: topK }),
  })
  return handle<MatchReport>(res)
}

export async function parsePdf(file: File): Promise<string> {
  const form = new FormData()
  form.append('file', file)
  const res = await fetch('/api/resume/parse', { method: 'POST', body: form })
  return (await handle<{ text: string }>(res)).text
}