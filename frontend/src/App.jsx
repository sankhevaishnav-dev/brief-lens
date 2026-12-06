
import { useState } from 'react'
import './App.css'

function App() {
  const [request, setRequest] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const analyzeBrief = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch(
        'http://127.0.0.1:8000/api/briefs/analyze',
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
    } catch (err) {
      setError(err.message || 'Could not connect to backend')
    } finally {
      setLoading(false)
    }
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
        <section>
          <h2>Analysis Results</h2>

          <h3>Project Brief</h3>
          {Object.entries(result.brief).map(([key, value]) => (
            <p key={key}><strong>{key.replaceAll('_', ' ')}:</strong> {value || 'TBC'}</p>
          ))}

          <h3>Requirements</h3>
          {result.requirements.map((item, i) => (
            <article key={i}>
              <strong>{item.text}</strong>
              <p>Status: {item.status}</p>
              <p>Source: "{item.source_quote}"</p>
              {item.reason && <p>{item.reason}</p>}
            </article>
          ))}

          <h3>Missing Information</h3>
          {result.missing_fields.map((item, i) => (
            <p key={i}>
              {item.field} — {item.value} ({item.priority})
            </p>
          ))}

          <h3>Critical Blockers</h3>
          {result.critical_blockers.map((item, i) => (
            <p key={i}>• {item}</p>
          ))}

          <h3>Deliverables</h3>
          {result.deliverables.map((item, i) => (
            <p key={i}><strong>{item.item}:</strong> {item.desc}</p>
          ))}

          <h3>Questions for Client</h3>
          {result.client_questions.map((item, i) => (
            <article key={i}>
              <p>{item.question}</p>
              <small>Priority: {item.priority}</small>
            </article>
          ))}
        </section>
      )}
    </main>
  )
}

export default App
