import { useEffect, useMemo, useRef, useState } from 'react'
import './App.css'

const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')
const SAMPLE_REQUEST = 'Need a website for my bakery, modern look, online orders, by next month.'

const readStoredValue = (key, fallback) => {
  try {
    const value = localStorage.getItem(key)
    return value === null ? fallback : value
  } catch {
    return fallback
  }
}

const readStoredProjects = () => {
  try {
    const value = JSON.parse(readStoredValue('brief-lens-projects', '[]'))
    return Array.isArray(value) ? value.filter(project => project && typeof project.id === 'string') : []
  } catch {
    return []
  }
}

const readStoredDraft = () => {
  try {
    const value = JSON.parse(readStoredValue('brief-lens-current-draft', 'null'))
    return value && typeof value === 'object' && !Array.isArray(value) ? value : {}
  } catch {
    return {}
  }
}

const writeStoredValue = (key, value) => {
  try {
    localStorage.setItem(key, value)
  } catch {
    // The workspace remains usable when browser storage is unavailable or full.
  }
}

function App() {
  const [theme, setTheme] = useState(() => {
    const storedTheme = readStoredValue('brief-lens-theme', 'light')
    return storedTheme === 'dark' ? 'dark' : 'light'
  })
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    writeStoredValue('brief-lens-theme', theme)
  }, [theme])
  const [draft] = useState(readStoredDraft)
  const [request, setRequest] = useState(draft.request || '')
  const [result, setResult] = useState(draft.result || null)
  const [brief, setBrief] = useState(draft.brief || {})
  const [briefEdits, setBriefEdits] = useState(draft.briefEdits || {})
  const [deliverables, setDeliverables] = useState(Array.isArray(draft.deliverables) ? draft.deliverables : [])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [reviewConfirmed, setReviewConfirmed] = useState(false)
  const [projects, setProjects] = useState(readStoredProjects)
  const [clientResponses, setClientResponses] = useState({})
  const [responseSaving, setResponseSaving] = useState(false)
  const [activeProjectId, setActiveProjectId] = useState(draft.activeProjectId || null)
  const reportRef = useRef(null)
  const workspaceRef = useRef(null)
  useEffect(() => {
    let cancelled = false
    fetch(`${API_BASE_URL}/api/briefs?limit=50`)
      .then(response => response.ok ? response.json() : Promise.reject(new Error('Saved briefs unavailable')))
      .then(data => {
        if (cancelled || !Array.isArray(data.briefs)) return
        const remote = data.briefs.map(item => ({
          id: item.id,
          title: item.title || item.original_request || 'Untitled project',
          savedAt: item.created_at,
          updatedAt: item.updated_at,
          request: item.original_request || '',
          result: item.result || null,
          brief: item.brief || {},
          briefEdits: item.brief_edits || {},
          deliverables: item.deliverables || [],
          clientResponses: item.client_responses || {},
          persisted: true,
        }))
        setProjects(current => {
          const localOnly = current.filter(project => !project.persisted)
          return [...remote, ...localOnly]
        })
      })
      .catch(() => {
        // Local browser projects remain available if the API is offline.
      })
    return () => { cancelled = true }
  }, [])

  const syncedProjects = useMemo(() => {
    if (!activeProjectId) return projects

    return projects.map(project => {
      if (project.id !== activeProjectId) return project

      const title = String(
        brief.project_name || brief.project_title || result?.original_request || request || 'Untitled project'
      ).trim().slice(0, 55)

      return {
        ...project,
        title,
        updatedAt: new Date().toISOString(),
        request: result?.original_request || request,
        result,
        brief,
        briefEdits,
        deliverables,
      }
    })
  }, [projects, activeProjectId, request, result, brief, briefEdits, deliverables])
  useEffect(() => {
    writeStoredValue('brief-lens-projects', JSON.stringify(syncedProjects))
  }, [syncedProjects])
  useEffect(() => {
    writeStoredValue('brief-lens-current-draft', JSON.stringify({
      request,
      result,
      brief,
      briefEdits,
      deliverables,
      activeProjectId,
    }))
  }, [request, result, brief, briefEdits, deliverables, activeProjectId])
  const saveProject = async () => {
    if (!result) return
    const title = String(brief.project_name || brief.project_title || result.original_request || 'Untitled project').trim().slice(0, 55)
    const payload = {
      title,
      original_request: result.original_request,
      result,
      brief,
      brief_edits: briefEdits,
      deliverables,
      client_responses: clientResponses,
      review_confirmed: reviewConfirmed,
    }
    try {
      const existingRemote = activeProjectId && projects.some(project => project.id === activeProjectId && project.persisted)
      const response = await fetch(existingRemote ? `${API_BASE_URL}/api/briefs/${activeProjectId}` : `${API_BASE_URL}/api/briefs`, {
        method: existingRemote ? 'PATCH' : 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      if (!response.ok) throw new Error('The API could not save this brief.')
      const saved = await response.json()
      const project = {
        id: saved.id || activeProjectId, title, savedAt: saved.created_at, updatedAt: saved.updated_at,
        request: result.original_request, result, brief, briefEdits, deliverables,
        clientResponses, persisted: true,
      }
      setProjects(current => [project, ...current.filter(item => item.id !== saved.id)])
      setActiveProjectId(saved.id)
      setNotice('Project saved to the BriefLens SQLite library.')
    } catch {
      setNotice('Could not save to SQLite. Your current browser draft is still available; check the API connection.')
    }
  }

  const exportApprovedPdf = async () => {
    if (!activeProjectId || !reviewConfirmed) return
    try {
      const update = await fetch(`${API_BASE_URL}/api/briefs/${activeProjectId}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          original_request: result.original_request, result, brief,
          brief_edits: briefEdits, deliverables, client_responses: clientResponses,
          review_confirmed: true,
        }),
      })
      if (!update.ok) throw new Error('Save before export failed')
      const response = await fetch(`${API_BASE_URL}/api/briefs/${activeProjectId}/export`)
      if (!response.ok) throw new Error('PDF export failed')
      const file = await response.blob()
      const url = URL.createObjectURL(file)
      const link = document.createElement('a')
      link.href = url
      link.download = `brief-lens-${activeProjectId}.pdf`
      document.body.appendChild(link)
      link.click()
      link.remove()
      URL.revokeObjectURL(url)
      setNotice('Approved PDF exported.')
    } catch {
      setNotice('Could not export the PDF. Check that the project is saved and the backend is running.')
    }
  }

  const saveClientResponses = async (event) => {
    event.preventDefault()
    if (!result) return
    setResponseSaving(true)
    try {
      let id = activeProjectId
      if (!id || !projects.some(project => project.id === id && project.persisted)) {
        const response = await fetch(`${API_BASE_URL}/api/briefs`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            original_request: result.original_request, result, brief,
            brief_edits: briefEdits, deliverables, client_responses: clientResponses,
            review_confirmed: reviewConfirmed,
          }),
        })
        if (!response.ok) throw new Error('Save failed')
        const saved = await response.json()
        id = saved.id
        setActiveProjectId(id)
        setProjects(current => [{ id, title: result.original_request.slice(0, 55), request: result.original_request, result, brief, briefEdits, deliverables, clientResponses, persisted: true, savedAt: saved.created_at }, ...current.filter(item => item.id !== id)])
      }
      const response = await fetch(`${API_BASE_URL}/api/briefs/${id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ client_responses: clientResponses }),
      })
      if (!response.ok) throw new Error('Response save failed')
      setNotice('Client answers saved with this brief.')
    } catch {
      setNotice('Could not save client answers. Save the project and check the API connection.')
    } finally {
      setResponseSaving(false)
    }
  }
  const openProject = (project) => {
    setActiveProjectId(project.id); setRequest(project.request || ''); setResult(project.result)
    setBrief(project.brief || {}); setBriefEdits(project.briefEdits || {}); setDeliverables(project.deliverables || []); setClientResponses(project.clientResponses || {}); setNotice(''); setReviewConfirmed(false)
    setTimeout(() => reportRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 0)
  }
  const startNewProject = () => {
    setActiveProjectId(null); setRequest(''); setResult(null); setBrief({}); setBriefEdits({}); setDeliverables([]); setClientResponses({})
    setError(''); setNotice(''); setReviewConfirmed(false)
    workspaceRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
  const deleteProject = async (id) => {
    const project = projects.find(item => item.id === id)
    if (project?.persisted) {
      try {
        const response = await fetch(`${API_BASE_URL}/api/briefs/${id}`, { method: 'DELETE' })
        if (!response.ok && response.status !== 404) throw new Error('Delete failed')
      } catch {
        setNotice('Could not delete the saved brief from SQLite. Please try again.')
        return
      }
    }
    setProjects(current => current.filter(project => project.id !== id))
    if (activeProjectId === id) setActiveProjectId(null)
  }

  const originalRequest = result?.original_request

  useEffect(() => {
    if (originalRequest) reportRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }, [originalRequest])

  const analyzeBrief = async (event) => {
    event.preventDefault()
    if (request.trim().length < 10) {
      setError('Please enter at least 10 characters describing your project.')
      return
    }
    setLoading(true)
    setError('')
    setNotice('')
    setReviewConfirmed(false)
    // Keep the previous report visible if a retry fails during a provider outage.
    try {
      const response = await fetch(`${API_BASE_URL}/api/briefs/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ original_request: request.trim() }),
      })
      const data = await response.json().catch(() => ({}))
      if (!response.ok) {
        const detail = typeof data.detail === 'string' ? data.detail : 'Analysis failed. Please try again.'
        throw new Error(detail)
      }
      if (!data || typeof data !== 'object' || Array.isArray(data)) {
        throw new Error('The analysis service returned an unexpected response. Please try again.')
      }
      setResult({
        ...data,
        requirements: Array.isArray(data.requirements) ? data.requirements : [],
        missing_fields: Array.isArray(data.missing_fields) ? data.missing_fields : [],
        critical_blockers: Array.isArray(data.critical_blockers) ? data.critical_blockers : [],
        client_questions: Array.isArray(data.client_questions) ? data.client_questions : [],
      })
      setBrief(data.brief && typeof data.brief === 'object' && !Array.isArray(data.brief) ? data.brief : {})
      setBriefEdits({})
      setDeliverables((Array.isArray(data.deliverables) ? data.deliverables : []).map((item, index) => ({ ...item, id: index, done: false })))
      setClientResponses({})
    } catch (err) {
      setError(err.message || 'Could not connect to the BriefLens API. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const updateBriefField = (key, value) => {
    setReviewConfirmed(false)
    setBrief(current => ({ ...current, [key]: value }))
    setBriefEdits(current => ({ ...current, [key]: true }))
  }

  const syncEditedOverview = (key, value) => {
    if (!/overview/i.test(key)) return
    const updatedOverview = String(value || '').trim()
    if (!updatedOverview) return

    const pageMatch = updatedOverview.match(/\b(\d+)[- ]page\b/i)
    const projectType = updatedOverview.match(
      /\b(photography portfolio|portfolio|e-commerce|ecommerce|restaurant|business)\b/i
    )?.[1]

    if (!pageMatch || !projectType) return

    const replacementText = pageMatch[1] + '-page ' + projectType + ' website'
    const editReason = 'Updated in the editable brief; this change has not been verified against the original request.'

    setResult(current => {
      if (!current) return current

      const isOldBusinessWebsite = text =>
        /\b\d+[- ]page\s+business\s+website\b/i.test(String(text || ''))

      const updatedRequirements = (current.requirements || []).map(item =>
        isOldBusinessWebsite(item.text)
          ? {
              ...item,
              text: replacementText,
              status: 'Unclear',
              source_quote: '',
              verification_status: 'quote_not_found',
              reason: editReason,
            }
          : item
      )

      const seen = new Set()
      const deduplicatedRequirements = updatedRequirements.filter(item => {
        const normalized = String(item.text || '').trim().toLowerCase()
        if (normalized === replacementText.toLowerCase()) {
          if (seen.has(normalized)) return false
          seen.add(normalized)
        }
        return true
      })

      return { ...current, requirements: deduplicatedRequirements }
    })

    setDeliverables(current =>
      current.map(item => {
        if (!/\b\d+[- ]page\s+business\s+website\b/i.test(String(item.item || ''))) return item
        return {
          ...item,
          item: replacementText,
          desc: 'A ' + replacementText + ' as specified in the edited project overview.',
        }
      })
    )
  }

  const copyText = async (text, label) => {
    if (!reviewConfirmed) {
      setNotice('Review the source evidence, open decisions, deliverables and questions, then confirm below before copying.')
      return
    }
    try {
      await navigator.clipboard.writeText(text)
      setNotice(`${label} copied to clipboard.`)
    } catch {
      setNotice('Clipboard access was blocked. Please select and copy the text manually.')
    }
  }
  const copyBrief = () => copyText(Object.entries(brief).map(([key, value]) => `${key.replaceAll('_', ' ')}: ${value || 'TBC'}${briefEdits[key] ? '\n[User-edited; not verified against the original request]' : ''}`).join('\n\n'), 'Project brief')
  const copyChecklist = () => {
    const requirements = (result.requirements || []).map(item => `${item.status}: ${item.text}\nSource: ${item.source_quote || 'Not provided'}${item.reason ? `\nReason: ${item.reason}` : ''}`)
    const missing = (result.missing_fields || []).map(item => `Missing: ${item.field} — ${item.value || 'TBC'} (${item.priority})`)
    const blockers = (result.critical_blockers || []).map(item => `Critical blocker: ${item}`)
    const outputs = deliverables.map(item => `Deliverable: [${item.done ? 'x' : ' '}] ${item.item} — ${item.desc}`)
    copyText([...requirements, ...missing, ...blockers, ...outputs].join('\n\n'), 'Checklist')
  }
  const copyQuestions = () => copyText((result.client_questions || []).map((item, index) => `${index + 1}. [${item.priority}] ${item.question}\nLinked gap: ${item.linked_gap}`).join('\n\n'), 'Client questions')

  const requirements = result?.requirements || []
  const confirmed = requirements.filter(item => item.status === 'Confirmed')
  const unclear = requirements.filter(item => item.status !== 'Confirmed')
  const missing = result?.missing_fields || []
  const questions = result?.client_questions || []
  const blockers = result?.critical_blockers || []
  const readiness = result?.readiness_score || null

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="BriefLens home">
          <img src="/brief-lens-mark.svg" alt="" />
          <span>Brief<span className="brand-accent">Lens</span></span>
        </a>
        <div className="topbar-right"><span className="topbar-note"><i /> AI-assisted project clarity</span><button className="theme-toggle" type="button" onClick={() => setTheme(current => current === 'light' ? 'dark' : 'light')} aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} mode`}><span aria-hidden="true">{theme === 'light' ? '☾' : '☀'}</span><span className="theme-toggle-label">{theme === 'light' ? 'Dark mode' : 'Light mode'}</span></button><a className="topbar-link" href="#workspace">Workspace <span>↘</span></a></div>
      </header>

      <section className="hero">
        <div className="hero-copy-block">
          <div className="eyebrow"><span className="eyebrow-dot" /> TURN THE BRIEF INTO A CLEAR PLAN</div>
          <h1>Good projects<br />start with <em>clarity.</em></h1>
          <p>Turn rough client requests into an organised, evidence-backed brief — with the gaps, decisions and questions made clear before work begins.</p>
          <a className="hero-cta" href="#workspace">Start analysing <span aria-hidden="true">↓</span></a>
          <div className="hero-trust"><span><b>01</b> Capture the request</span><span><b>02</b> Find what’s missing</span><span><b>03</b> Review with confidence</span></div>
        </div>
        <div className="hero-art" aria-hidden="true">
          <div className="art-orbit orbit-one" /><div className="art-orbit orbit-two" />
          <div className="art-sheet sheet-back"><span /><span /><span /></div>
          <div className="art-sheet sheet-front"><div className="art-sheet-head"><img src="/brief-lens-mark.svg" alt="" /><span>BRIEF OVERVIEW</span><i>●</i></div><div className="art-line long" /><div className="art-line medium" /><div className="art-highlight"><b>✓</b><span><strong>Requirements found</strong><small>Evidence linked to the source</small></span></div><div className="art-line short" /><div className="art-dots"><i /><i /><i /></div></div>
          <div className="art-bubble"><span>✦</span> Clarity, at a glance</div>
        </div>
      </section>

      <section className="workflow-strip" aria-label="How BriefLens works">
        <div><span className="workflow-number">01</span><span><b>Paste</b><small>Start with the source</small></span></div><span className="workflow-arrow">→</span>
        <div><span className="workflow-number">02</span><span><b>Analyse</b><small>Evidence and gaps</small></span></div><span className="workflow-arrow">→</span>
        <div><span className="workflow-number">03</span><span><b>Refine</b><small>Edit, review and share</small></span></div>
      </section>

      <section className="workspace" id="workspace" ref={workspaceRef} aria-labelledby="input-heading">
        <div className="workspace-intro"><div><span className="section-kicker">YOUR WORKSPACE</span><h2 id="input-heading">Let’s make sense of it.</h2><p>Start by sharing the client’s original words. We’ll organise the details without guessing what they meant.</p></div><div className="workspace-badge"><span>✳</span> Your brief, made clearer</div></div>
        <section className="workspace-tools panel" aria-label="Round 2 workspace features">
          <div className="saved-projects-head"><div><span className="field-label">ROUND 2 WORKSPACE</span><h3>Project tools</h3><p>Access the supporting features for managing and finalising a brief.</p></div></div>
          <div className="workspace-tools-grid">
            <a href="#saved-projects">Saved briefs <small>Store, reopen and manage projects</small></a>
            <a href="#client-responses">Client responses <small>Record answers to open questions</small></a>
            <a href="#readiness-heading">Readiness score <small>Review checklist completeness</small></a>
            <a href="#editable-brief">Review & PDF export <small>Edit, confirm and export your brief</small></a>
          </div>
          <p className="workspace-tools-note">Analyse a request to populate the report tools. PDF export becomes available after saving and confirming human review.</p>
        </section>
        <section className="saved-projects panel" id="saved-projects" aria-label="Saved projects">
          <div className="saved-projects-head"><div><span className="field-label">YOUR LIBRARY</span><h3>Saved projects <span>{projects.length}</span></h3></div><button className="secondary-button" type="button" onClick={startNewProject}>＋ New project</button></div>
          <div className="saved-project-list">{syncedProjects.length === 0 ? <p className="empty-state">No saved briefs yet. Analyse a request and choose “Save project” to add it to your library.</p> : syncedProjects.map(project => <article className="saved-project-row" key={project.id}><button className="saved-project-open" type="button" onClick={() => openProject(project)}><strong>{project.title}</strong><small>Updated {new Date(project.updatedAt || project.savedAt).toLocaleDateString()}</small></button><button className="saved-project-delete" type="button" aria-label={`Delete ${project.title}`} onClick={() => deleteProject(project.id)}>Delete</button></article>)}</div>
        </section>}
        <div className="input-panel panel">
          <div className="panel-heading"><div><span className="field-label">PROJECT REQUEST</span><h3>What does the client need?</h3></div><button className="sample-button" type="button" onClick={() => { setRequest(SAMPLE_REQUEST); setError('') }}>Try a sample <span>↗</span></button></div>
          <form onSubmit={analyzeBrief}>
            <label className="sr-only" htmlFor="project-request">Client project request</label>
            <textarea id="project-request" value={request} onChange={event => setRequest(event.target.value)} placeholder="Paste an email, message or rough project description…\n\nThe more original detail you include, the better the evidence trail." minLength={10} maxLength={10000} required aria-describedby="input-help" />
            <div className="input-meta"><span id="input-help"><span className="meta-check">✓</span> Keep the original wording for better source verification.</span><span className={request.length > 9500 ? 'count near-limit' : 'count'}>{request.length.toLocaleString()} <span>/ 10,000</span></span></div>
            <div className="form-footer"><p className="privacy-note"><span>ⓘ</span> Processed using Gemini AI, with Groq as an optional fallback when configured. Avoid including sensitive personal or confidential information.</p><button className="primary-button" type="submit" disabled={loading || request.trim().length < 10}>{loading ? <><span className="spinner" /> Analysing…</> : <>Analyse my brief <span aria-hidden="true">→</span></>}</button></div>
          </form>
          {error && <div className="feedback error" role="alert">{error}</div>}
          {notice && <div className="feedback success" role="status">{notice}</div>}
          {loading && <div className="loading-panel" role="status"><span className="loading-orb" /><div><strong>Putting the pieces together</strong><p>Reviewing the request, checking evidence and identifying decisions that still need an answer. This may take a little while.</p><div className="loading-track"><i /></div></div></div>}
        </div>
      </section>

      {result && (
        <div className="report" aria-live="polite" ref={reportRef}>
          <div className="report-title"><div><span className="section-kicker">YOUR ANALYSIS</span><h2>A clearer picture.</h2><p>Here’s what we found. Review the evidence and resolve open decisions before agreeing on scope.</p></div><div className="report-actions"><button className="secondary-button" type="button" onClick={saveProject}>Save project</button><button className="secondary-button" type="button" onClick={() => workspaceRef.current?.scrollIntoView({ behavior: "smooth", block: "start" })}>Back to workspace</button><span className="report-chip"><i /> Ready to review</span></div></div>
          <nav className="report-nav" aria-label="Jump to report section"><a href="#evidence">Evidence</a><a href="#decisions">Open decisions</a><a href="#deliverables">Deliverables</a><a href="#questions">Client questions</a><a href="#client-responses">Client responses</a><a href="#editable-brief">Editable brief</a></nav>
          <div className="report-content">
          <section className="source-card panel"><div className="card-title"><span className="number-tag">01</span><div><h3>Original request</h3><p>Your source of truth for this analysis</p></div></div><blockquote>{result.original_request}</blockquote></section>
          <section className="project-type-strip panel" aria-label="Detected project type"><span className="field-label">CHECKLIST USED</span><strong>{({ website: "Website", mobile_app: "Mobile application", general_software: "General software", graphic_design: "Graphic design", content_writing: "Content writing", marketing_campaign: "Marketing campaign" })[result.project_type] || "General software"}</strong><span>Gap checks are selected for this project category.</span></section>
          <div className="summary-grid">
            <div className="summary-card"><span className="summary-icon green">✓</span><span className="summary-label">Confirmed</span><strong>{confirmed.length}</strong><small>Supported by source wording</small></div>
            <div className="summary-card"><span className="summary-icon amber">!</span><span className="summary-label">Needs clarity</span><strong>{unclear.length}</strong><small>Review before sign-off</small></div>
            <div className="summary-card"><span className="summary-icon slate">?</span><span className="summary-label">Open decisions</span><strong>{missing.length}</strong><small>Still to confirm with client</small></div>
          </div>
          {readiness && readiness.total_fields > 0 && <section className="panel readiness-panel" aria-labelledby="readiness-heading">
            <div className="readiness-heading"><div><span className="field-label">PROJECT READINESS</span><h3 id="readiness-heading">Brief completeness</h3><p>Resolved applicable checklist fields, based on the current analysis.</p></div><strong className="readiness-value">{readiness.score}%</strong></div>
            <div className="readiness-track" role="progressbar" aria-label="Project brief completeness" aria-valuemin="0" aria-valuemax="100" aria-valuenow={readiness.score}><span style={{ width: `${readiness.score}%` }} /></div>
            <p className="readiness-count">{readiness.resolved_fields} of {readiness.total_fields} applicable required fields resolved</p>
            {readiness.critical_unresolved?.length > 0 && <div className="readiness-blockers"><strong>Critical unresolved blockers</strong>{readiness.critical_unresolved.map((field, index) => <span key={index}>{field}</span>)}</div>}
            <p className="readiness-note">This score measures checklist information completeness, not project success or whether each detail was interpreted correctly. Review the source evidence and blockers before agreeing on scope.</p>
          </section>}
          <section className="panel report-section" id="evidence"><div className="card-title"><span className="number-tag">02</span><div><h3>Requirements evidence</h3><p>See what was found and the exact wording behind it.</p></div></div>
            {requirements.length === 0 && <p className="empty-state">No requirements were returned for this request.</p>}
            {requirements.map((item, index) => <article className="requirement-row" key={index}><div className="requirement-top"><span className={item.status === 'Confirmed' ? 'status-pill confirmed' : 'status-pill unclear'}>{item.status}</span><span className="verification">{item.verification_status === 'quote_found' ? '✓ Source quote found' : '○ Quote not verified'}</span></div><h4>{item.text}</h4><div className="quote-box"><span>SOURCE EVIDENCE</span><p>{item.source_quote ? `“${item.source_quote}”` : 'No source quote provided'}</p></div>{item.reason && <p className="reason">{item.reason}</p>}</article>)}
            <p className="disclaimer">A matching quote confirms the wording appears in the request; it does not guarantee the meaning was interpreted correctly. Human review is essential.</p>
          </section>
          <section className="panel report-section" id="decisions"><div className="card-title"><span className="number-tag">03</span><div><h3>Missing decisions & blockers</h3><p>Keep assumptions out of the brief. Unconfirmed details stay TBC.</p></div></div>
            {missing.length === 0 ? <p className="empty-state">No missing fields were identified by the checklist.</p> : missing.map((item, index) => <div className="missing-row" key={index}><div><strong>{item.field}</strong><span>{item.value || 'TBC'}</span></div><span className={item.priority === 'high' ? 'priority high' : 'priority'}>{item.priority} priority</span></div>)}
            {blockers.length > 0 && <div className="blocker-box"><strong>⚑ Critical blockers to resolve</strong>{blockers.map((item, index) => <p key={index}>{item}</p>)}</div>}
          </section>
          <section className="panel report-section" id="deliverables"><div className="card-title"><span className="number-tag">04</span><div><h3>Deliverables to review</h3><p>Track the outputs expected before agreeing on scope.</p></div></div>
            {deliverables.length === 0 ? <p className="empty-state">No deliverables were identified.</p> : deliverables.map(item => <label className="deliverable-row" key={item.id}><input type="checkbox" checked={item.done} onChange={event => { setReviewConfirmed(false); setDeliverables(current => current.map(deliverable => deliverable.id === item.id ? { ...deliverable, done: event.target.checked } : deliverable)) }} /><span><strong>{item.item}</strong><small>{item.desc}</small></span></label>)}
          </section>
          <section className="panel report-section" id="questions"><div className="card-title"><span className="number-tag">05</span><div><h3>Questions for the client</h3><p>Prioritised follow-ups connected to unresolved details.</p></div></div>
            {questions.length === 0 ? <p className="empty-state">No follow-up questions were generated.</p> : questions.map((item, index) => <article className="question-row" key={index}><span className="question-index">{String(index + 1).padStart(2, '0')}</span><div><p>{item.question}</p><div className="question-meta"><span className={item.priority === 'high' ? 'priority high' : 'priority'}>{item.priority} priority</span><span>Linked gap: {item.linked_gap}</span></div></div></article>)}
          </section>
          <section className="panel report-section" id="client-responses"><div className="card-title"><span className="number-tag">06</span><div><h3>Client response form</h3><p>Record the client’s answers manually, then keep them with this saved brief.</p></div></div>
            <form className="client-response-form" onSubmit={saveClientResponses}>
              {questions.length === 0 ? <p className="empty-state">There are no open questions to answer.</p> : questions.map((item, index) => <label className="brief-field" key={index}><span>{item.question}<small className="edit-provenance">Linked gap: {item.linked_gap}</small></span><textarea rows={2} value={clientResponses[index] || ''} placeholder="Record the client's response…" onChange={event => { setReviewConfirmed(false); setClientResponses(current => ({ ...current, [index]: event.target.value })) }} /></label>)}
              <button className="secondary-button" type="submit" disabled={responseSaving || questions.length === 0}>{responseSaving ? 'Saving answers…' : 'Save client answers'}</button>
            </form>
          </section>
          <section className="panel brief-panel" id="editable-brief"><div className="card-title"><span className="number-tag">07</span><div><h3>Your editable project brief</h3><p>Make changes here before copying or sharing.</p></div></div>
            <div className="brief-fields">{Object.entries(brief).map(([key, value]) => <label className="brief-field" key={key}><span>{key.replaceAll('_', ' ')}{briefEdits[key] && <small className="edit-provenance">User-edited · not source-verified</small>}</span><textarea rows={2} value={value || ''} placeholder="TBC — confirm with the client" onChange={event => updateBriefField(key, event.target.value)} onBlur={event => syncEditedOverview(key, event.currentTarget.value)} /></label>)}</div>
            <div className="review-confirmation"><label htmlFor="review-confirmation"><input id="review-confirmation" type="checkbox" checked={reviewConfirmed} onChange={event => setReviewConfirmed(event.target.checked)} /> <span>I have reviewed the original request, source quotes, unresolved decisions, deliverables and client questions. I understand that edits are not verified against the source.</span></label></div>
            <div className="copy-actions"><button type="button" className="primary-button" onClick={copyBrief} disabled={!reviewConfirmed}>Copy edited brief <span>↗</span></button><button type="button" className="secondary-button" onClick={copyChecklist} disabled={!reviewConfirmed}>Copy checklist</button><button type="button" className="secondary-button" onClick={copyQuestions} disabled={!reviewConfirmed}>Copy questions</button></div>
            {activeProjectId && projects.some(project => project.id === activeProjectId && project.persisted) && reviewConfirmed && <button type="button" className="secondary-button" onClick={exportApprovedPdf}>Export approved PDF ↗</button>}
            <p className="review-note">Confirming review enables copying; it does not make AI output an agreed project specification. Obtain client agreement separately.</p>
          </section>
          <div className="report-end"><span>BRIEFLENS · PROJECT CLARITY WORKSPACE</span><button className="text-button" type="button" onClick={startNewProject}>＋ Start a new project</button></div>
          </div>
        </div>
      )}
      <footer className="footer"><a className="footer-brand" href="#"><img src="/brief-lens-mark.svg" alt="" /> Brief<span>Lens</span></a><span>Clearer briefs. Better beginnings.</span><a href="#workspace">Back to workspace ↑</a></footer>
    </main>
  )
}
export default App
