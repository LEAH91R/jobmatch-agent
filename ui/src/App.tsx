import { useState } from 'react'
import { matchResume, parsePdf, type MatchReport } from './api'
import './App.css'

function App() {
  const [resume, setResume] = useState('')
  const [topK, setTopK] = useState(3)
  const [report, setReport] = useState<MatchReport | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function onFile(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (!file) return
    setError('')
    try {
      setResume(await parsePdf(file))
    } catch (err) {
      setError((err as Error).message)
    }
  }

  async function onMatch() {
    setLoading(true)
    setError('')
    setReport(null)
    try {
      setReport(await matchResume(resume, topK))
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="page">
      <header>
        <h1>JobMatch Agent</h1>
        <p className="subtitle">An AI agent that reads your resume, searches jobs with RAG and explains the fit.</p>
      </header>

      <section className="card">
        <label className="label">Paste your resume, or upload a PDF</label>
        <textarea
          value={resume}
          onChange={(e) => setResume(e.target.value)}
          placeholder="Paste the text of your resume here..."
          rows={10}
        />
        <div className="row">
          <input type="file" accept=".pdf" onChange={onFile} />
          <label>
            Jobs to return:{' '}
            <select value={topK} onChange={(e) => setTopK(Number(e.target.value))}>
              {[1, 2, 3, 4, 5].map((n) => <option key={n}>{n}</option>)}
            </select>
          </label>
          <button onClick={onMatch} disabled={loading || resume.trim().length < 50}>
            {loading ? 'The agent is working...' : 'Find matching jobs'}
          </button>
        </div>
        {error && <p className="error">{error}</p>}
      </section>

      {report && (
        <>
          <p className="summary">{report.summary}</p>

          {report.matches.map((m) => (
            <article key={m.job_id} className="card match">
              <div className="match-head">
                <div>
                  <h2>{m.title}</h2>
                  <span className="company">{m.company}</span>
                </div>
                <div className="score">{m.fit_score}<small>/100</small></div>
              </div>
              <div className="bar"><div style={{ width: `${m.fit_score}%` }} /></div>
              <p>{m.reasoning}</p>
              <p className="label">Skill coverage: {m.skill_coverage}%</p>
              <div className="chips">
                {m.matched_skills.map((s) => <span key={s} className="chip ok">{s}</span>)}
                {m.missing_skills.map((s) => <span key={s} className="chip missing">{s}</span>)}
              </div>
              <p className="label">Resume tips</p>
              <ul>{m.resume_tips.map((t) => <li key={t}>{t}</li>)}</ul>
            </article>
          ))}

          <details className="card">
            <summary>How the agent worked ({report.steps.length} tool calls)</summary>
            <ol className="steps">
              {report.steps.map((s, i) => (
                <li key={i}>
                  <code>{s.tool}({JSON.stringify(s.args)})</code>
                  <div className="preview">{s.result_preview}</div>
                </li>
              ))}
            </ol>
          </details>
        </>
      )}
    </main>
  )
}

export default App
