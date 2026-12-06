
import { useState } from 'react'
import './App.css'

const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\\/$/, '')

function App() {
  const [request, setRequest] = useState('')
  const [result, setResult] = useState(null)
  const [brief, setBrief] = useState({})
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const analyzeBrief = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch(
        \x60${API_BASE_URL}/api/briefs/analyze\x60,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ original_request: request }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Analysis failed')
      }

      setResult(data)
      setBrief(data.brief || {})
    } catch (err) {
      setError(err.message || 'Could not connect to backend')
    } finally {
      setLoading(false)
    }
  }

  const copyText = async (text) => {
    try {
      await navigator.clipboard.writeText(text)
      alert('Copied successfully!')
    } catch {
      alert('Could not copy. Please copy manually.')
    }
  }

  const copyBrief = () => {
    const text = Object.entries(brief)
      .map(([key, value]) => `${key.replaceAll('_', ' ')}: ${value}`)
      .join('\n')
    copyText(text)
  }

  const copyChecklist = () => {
    const requirements = (result.requirements || [])
      .map(item => `${item.status}: ${item.text}\nSource: ${item.source_quote}`)
    const missing = (result.missing_fields || [])
      .map(item => `Missing: ${item.field} (${item.priority})`)
    copyText([...requirements, ...missing].join('\n\n'))
  }

  const copyQuestions = () => {
    const questions = (result.client_questions || [])
      .map((item, i) => `${i + 1}. ${item.question} (${item.priority})`)
    copyText(questions.join('\n'))
  }

  return (
    <main>
      <header>
        <h1>BriefLens</h1>
        <p>Turn unclear client requests into clear project briefs.</p>
      </header>

      <section>
        <h2>Analyze a project request</h2>
        <form onSubmit={analyzeBrief}>
          <textarea
            value={request}
            onChange={(e) => setRequest(e.target.value)}
            placeholder="Paste your client's project request here..."
            minLength={10}
            maxLength={10000}
            required
          />
          <button disabled={loading}>
            {loading ? 'Analyzing...' : 'Analyze Request'}
          </button>
        </form>
        {error && <p role="alert">{error}</p>}
      </section>

      {result && (
        <>
          <section>
            <h2>Original Request</h2>
            <p>{result.original_request}</p>
          </section>

          <section>
            <h2>Editable Project Brief</h2>
            {Object.entries(brief).map(([key, value]) => (
              <div key={key}>
                <p><strong>{key.replaceAll('_', ' ')}</strong></p>
                <textarea
                  value={value || ''}
                  onChange={(e) =>
                    setBrief({ ...brief, [key]: e.target.value })
                  }
                  rows={3}
                />
              </div>
            ))}
            <button type="button" onClick={copyBrief}>
              Copy Brief
            </button>
          </section>

          <section>
            <h2>Requirements Checklist</h2>
            {(result.requirements || []).map((item, i) => (
              <article key={i}>
                <strong>{item.status}: {item.text}</strong>
                <p>Source: "{item.source_quote}"</p>
                {item.reason && <p>{item.reason}</p>}
              </article>
            ))}

            <h3>Missing Information</h3>
            {(result.missing_fields || []).map((item, i) => (
              <p key={i}>
                {item.field} — {item.value} ({item.priority})
              </p>
            ))}

            <h3>Critical Blockers</h3>
            {(result.critical_blockers || []).map((item, i) => (
              <p key={i}>{item}</p>
            ))}

            <button type="button" onClick={copyChecklist}>
              Copy Checklist
            </button>
          </section>

          <section>
            <h2>Deliverables</h2>
            {(result.deliverables || []).map((item, i) => (
              <article key={i}>
                <strong>{item.item}</strong>
                <p>{item.desc}</p>
              </article>
            ))}
          </section>

          <section>
            <h2>Questions for Client</h2>
            {(result.client_questions || []).map((item, i) => (
              <article key={i}>
                <p>{item.question}</p>
                <small>Priority: {item.priority}</small>
              </article>
            ))}
            <button type="button" onClick={copyQuestions}>
              Copy Questions
            </button>
          </section>
        </>
      )}
    </main>
  )
}

export default App
