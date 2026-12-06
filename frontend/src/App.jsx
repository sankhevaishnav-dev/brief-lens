import { useState } from 'react'
import './App.css'

const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')
const SAMPLE_REQUEST = 'Need a website for my bakery, modern look, online orders, by next month.'

function App() {
  const [request, setRequest] = useState('')
  const [result, setResult] = useState(null)
  const [brief, setBrief] = useState({})
  const [deliverables, setDeliverables] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const analyzeBrief = async (event) => {
    event.preventDefault()
    if (request.trim().length < 10) {
      setError('Please enter at least 10 characters describing your project.')
      return
    }

    setLoading(true)
    setError('')
    setNotice('')
    setResult(null)

    try {
      const response = await fetch(`${API_BASE_URL}/api/briefs/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ original_request: request.trim() }),
      })
      const data = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(data.detail || 'Analysis failed. Please try again.')
      setResult(data)
      setBrief(data.brief || {})
      setDeliverables((data.deliverables || []).map((item, index) => ({ ...item, id: index, done: false })))
    } catch (err) {
      setError(err.message || 'Could not connect to the BriefLens API. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const copyText = async (text, label) => {
    try {
      await navigator.clipboard.writeText(text)
      setNotice(`${label} copied to clipboard.`)
    } catch {
      setNotice('Clipboard access was blocked. Please select and copy the text manually.')
    }
  }

  const copyBrief = () => copyText(
    Object.entries(brief).map(([key, value]) => `${key.replaceAll('_', ' ')}: ${value || 'TBC'}`).join('\n\n'),
    'Project brief'
  )

  const copyChecklist = () => {
    const requirements = (result.requirements || []).map(item =>
      `${item.status}: ${item.text}\nSource: ${item.source_quote || 'Not provided'}${item.reason ? `\nReason: ${item.reason}` : ''}`
    )
    const missing = (result.missing_fields || []).map(item =>
      `Missing: ${item.field} — ${item.value || 'TBC'} (${item.priority})`
    )
    const blockers = (result.critical_blockers || []).map(item => `Critical blocker: ${item}`)
    const outputs = deliverables.map(item => `Deliverable: [${item.done ? 'x' : ' '}] ${item.item} — ${item.desc}`)
    copyText([...requirements, ...missing, ...blockers, ...outputs].join('\n\n'), 'Checklist')
  }

  const copyQuestions = () => copyText(
    (result.client_questions || []).map((item, index) =>
      `${index + 1}. [${item.priority}] ${item.question}\nLinked gap: ${item.linked_gap}`
    ).join('\n\n'),
    'Client questions'
  )

  const count = request.length
  const requirements = result?.requirements || []
  const confirmed = requirements.filter(item => item.status === 'Confirmed')
  const unclear = requirements.filter(item => item.status !== 'Confirmed')
  const missing = result?.missing_fields || []

  return (
    <main className="app-shell">
      <nav className="topbar" aria-label="Main navigation">
        <a className="brand" href="#" aria-label="BriefLens home"><span className="brand-mark">B</span> BriefLens</a>
        <span className="topbar-note">AI-assisted project clarity</span>
      </nav>

      <section className="hero">
        <div className="eyebrow"><span className="eyebrow-dot" /> FROM REQUEST TO READY-TO-REVIEW BRIEF</div>
        <h1>Make every project<br /><span>clear from the start.</span></h1>
        <p className="hero-copy">Turn scattered client requests into structured requirements, clear gaps and the right questions — before work begins.</p>
        <div className="steps" aria-label="How BriefLens works">
          <div className="step active"><span>01</span><div><strong>Paste</strong><small>Client request</small></div></div>
          <div className="step-line" />
          <div className="step"><span>02</span><div><strong>Analyse</strong><small>Evidence & gaps</small></div></div>
          <div className="step-line" />
          <div className="step"><span>03</span><div><strong>Review</strong><small>Edit & share</small></div></div>
        </div>
      </section>

      <section className="input-panel panel" aria-labelledby="input-heading">
        <div className="panel-heading">
          <div><span className="section-kicker">START WITH THE SOURCE</span><h2 id="input-heading">Paste a project request</h2></div>
          <button className="text-button" type="button" onClick={() => { setRequest(SAMPLE_REQUEST); setError(''); }}>Use bakery example ↗</button>
        </div>
        <form onSubmit={analyzeBrief}>
          <label className="sr-only" htmlFor="project-request">Client project request</label>
          <textarea id="project-request" value={request} onChange={event => setRequest(event.target.value)} placeholder="Paste the client's message, project description or rough requirements here..." minLength={10} maxLength={10000} required aria-describedby="input-help" />
          <div className="input-meta"><span id="input-help">Include as much of the original wording as possible.</span><span className={count > 9500 ? 'count near-limit' : 'count'}>{count.toLocaleString()} / 10,000</span></div>
          <div className="form-footer"><p className="privacy-note">Your request is processed by an external AI provider (Gemini). Avoid pasting unnecessary confidential or personal information.</p><button className="primary-button" type="submit" disabled={loading || request.trim().length < 10}>{loading ? <><span className="spinner" /> Analysing request…</> : <>Analyse request <span aria-hidden="true">→</span></>}</button></div>
        </form>
        {error && <div className="feedback error" role="alert">{error}</div>}
        {notice && <div className="feedback success" role="status">{notice}</div>}
        {loading && <div className="loading-panel" role="status"><span className="loading-orb" /><div><strong>Reading your project request</strong><p>Checking evidence, identifying missing decisions and preparing questions. This can take a little while.</p></div></div>}
      </section>

      {result && (
        <div className="report" aria-live="polite">
          <div className="report-title"><div><span className="section-kicker">ANALYSIS REPORT</span><h2>Your project, made clearer.</h2><p>Review the evidence and unresolved decisions before using this brief.</p></div><span className="report-chip">Ready for review</span></div>

          <section className="source-card panel">
            <div className="card-title"><span className="number-tag">01</span><div><h3>Original request</h3><p>The source wording used for this analysis</p></div></div>
            <blockquote>{result.original_request}</blockquote>
          </section>

          <div className="summary-grid">
            <div className="summary-card"><span className="summary-icon green">✓</span><strong>{confirmed.length}</strong><span>Confirmed</span></div>
            <div className="summary-card"><span className="summary-icon amber">!</span><strong>{unclear.length}</strong><span>Needs clarification</span></div>
            <div className="summary-card"><span className="summary-icon slate">?</span><strong>{missing.length}</strong><span>Missing decisions</span></div>
          </div>

          <section className="panel report-section">
            <div className="card-title"><span className="number-tag">02</span><div><h3>Requirements evidence</h3><p>Each item should be checked against the original request.</p></div></div>
            {requirements.length === 0 && <p className="empty-state">No requirements were returned for this request.</p>}
            {requirements.map((item, index) => (
              <article className="requirement-row" key={index}>
                <div className="requirement-top"><span className={item.status === 'Confirmed' ? 'status-pill confirmed' : 'status-pill unclear'}>{item.status}</span><span className="verification">{item.verification_status === 'quote_found' ? 'Quote found' : 'Quote not verified'}</span></div>
                <h4>{item.text}</h4>
                <div className="quote-box"><span> SOURCE EVIDENCE </span><p>{item.source_quote ? `“${item.source_quote}”` : 'No source quote provided'}</p></div>
                {item.reason && <p className="reason">{item.reason}</p>}
              </article>
            ))}
            <p className="disclaimer">A matching quote confirms that wording appears in the request; it does not guarantee that its meaning was interpreted correctly. Human review is essential.</p>
          </section>

          <section className="panel report-section">
            <div className="card-title"><span className="number-tag">03</span><div><h3>Missing decisions & blockers</h3><p>Items that still need an answer. Missing values remain TBC.</p></div></div>
            {missing.length === 0 ? <p className="empty-state">No missing fields were identified by the checklist.</p> : missing.map((item, index) => (
              <div className="missing-row" key={index}><div><strong>{item.field}</strong><span>{item.value || 'TBC'}</span></div><span className={item.priority === 'high' ? 'priority high' : 'priority'}>{item.priority} priority</span></div>
            ))}
            {(result.critical_blockers || []).length > 0 && <div className="blocker-box"><strong>Critical blockers to resolve</strong>{result.critical_blockers.map((item, index) => <p key={index}>⚑ {item}</p>)}</div>}
          </section>

          <section className="panel report-section">
            <div className="card-title"><span className="number-tag">04</span><div><h3>Deliverables to review</h3><p>Track what is expected before agreeing on scope.</p></div></div>
            {deliverables.length === 0 ? <p className="empty-state">No deliverables were identified.</p> : deliverables.map(item => (
              <label className="deliverable-row" key={item.id}><input type="checkbox" checked={item.done} onChange={event => setDeliverables(current => current.map(deliverable => deliverable.id === item.id ? { ...deliverable, done: event.target.checked } : deliverable))} /><span><strong>{item.item}</strong><small>{item.desc}</small></span></label>
            ))}
          </section>

          <section className="panel report-section">
            <div className="card-title"><span className="number-tag">05</span><div><h3>Questions for the client</h3><p>Prioritised questions connected to unresolved project details.</p></div></div>
            {(result.client_questions || []).length === 0 ? <p className="empty-state">No follow-up questions were generated.</p> : result.client_questions.map((item, index) => (
              <article className="question-row" key={index}><span className="question-index">{String(index + 1).padStart(2, '0')}</span><div><p>{item.question}</p><div className="question-meta"><span className={item.priority === 'high' ? 'priority high' : 'priority'}>{item.priority} priority</span><span>Linked to: {item.linked_gap}</span></div></div></article>
            ))}
          </section>

          <section className="panel brief-panel">
            <div className="card-title"><span className="number-tag">06</span><div><h3>Editable project brief</h3><p>Review and update each field before copying.</p></div></div>
            <div className="brief-fields">{Object.entries(brief).map(([key, value]) => (
              <label className="brief-field" key={key}><span>{key.replaceAll('_', ' ')}</span><textarea rows={2} value={value || ''} placeholder="TBC — confirm with the client" onChange={event => setBrief(current => ({ ...current, [key]: event.target.value }))} /></label>
            ))}</div>
            <div className="copy-actions"><button type="button" className="primary-button" onClick={copyBrief}>Copy edited brief</button><button type="button" className="secondary-button" onClick={copyChecklist}>Copy checklist</button><button type="button" className="secondary-button" onClick={copyQuestions}>Copy questions</button></div>
            <p className="review-note">Review all generated content with the client. AI-generated analysis is a starting point, not an agreed project specification.</p>
          </section>
          <div className="report-end"><span>BRIEFLENS · PROJECT CLARITY WORKSPACE</span><button className="text-button" type="button" onClick={() => { setResult(null); setNotice(''); window.scrollTo({ top: 0, behavior: 'smooth' }) }}>Analyse another request ↑</button></div>
        </div>
      )}

      <footer className="footer"><span>BriefLens</span><span>Clearer briefs. Better beginnings.</span></footer>
    </main>
  )
}

export default App
