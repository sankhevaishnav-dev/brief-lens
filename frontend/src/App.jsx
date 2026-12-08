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
  const [activeProjectId, setActiveProjectId] = useState(draft.activeProjectId || null)
  const [activeProjectToken, setActiveProjectToken] = useState(draft.activeProjectToken || null)
  const [clientReply, setClientReply] = useState(draft.clientReply || '')
  const [clientAnswers, setClientAnswers] = useState(draft.clientAnswers || {})
  const [versionHistory, setVersionHistory] = useState([])
  const [historyOpen, setHistoryOpen] = useState(false)
  const reportRef = useRef(null)
  const workspaceRef = useRef(null)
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
        clientReply,
        clientAnswers,
      }
    })
  }, [projects, activeProjectId, request, result, brief, briefEdits, deliverables, clientReply, clientAnswers])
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
      activeProjectToken,
      clientReply,
      clientAnswers,
    }))
  }, [request, result, brief, briefEdits, deliverables, activeProjectId, activeProjectToken, clientReply, clientAnswers])
  const saveProject = async () => {
    if (!result) return
    const payload = {
      request: result.original_request,
      result,
      brief,
      briefEdits,
      deliverables,
      clientReply,
      clientAnswers,
    }
    const title = String(brief.project_name || brief.project_title || result.original_request || 'Untitled project').trim().slice(0, 55)
    try {
      const response = await fetch(
        activeProjectId && activeProjectToken
          ? `${API_BASE_URL}/api/briefs/${encodeURIComponent(activeProjectId)}`
          : `${API_BASE_URL}/api/briefs`,
        {
          method: activeProjectId && activeProjectToken ? 'PATCH' : 'POST',
          headers: {
            'Content-Type': 'application/json',
            ...(activeProjectToken ? { 'X-Project-Token': activeProjectToken } : {}),
          },
          body: JSON.stringify({ data: payload }),
        },
      )
      const data = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(data.detail || 'Server storage is unavailable.')
      const id = data.id
      const token = data.access_token || activeProjectToken
      const project = {
        id, accessToken: token, title, savedAt: data.created_at || new Date().toISOString(),
        updatedAt: data.updated_at || new Date().toISOString(), ...payload,
      }
      setProjects(current => [project, ...current.filter(item => item.id !== id)])
      setActiveProjectId(id)
      setActiveProjectToken(token)
      setNotice(`Project saved securely to the server (version ${data.version}). Keep this browser profile private because it stores the project access token.`)
    } catch (err) {
      if (activeProjectId && activeProjectToken) {
        setNotice(`Server update failed; your existing saved copy and access token were kept. ${err.message}`)
        return
      }
      // Preserve the original local-only workflow when server storage is unavailable.
      const id = activeProjectId || crypto.randomUUID()
      const project = { id, title, savedAt: new Date().toISOString(), ...payload }
      setProjects(current => [project, ...current.filter(item => item.id !== id)])
      setActiveProjectId(id)
      setActiveProjectToken(null)
      setNotice(`Saved in this browser only. Server save failed: ${err.message}`)
    }
  }
  const openProject = async (project) => {
    setActiveProjectId(project.id)
    setActiveProjectToken(project.accessToken || null)
    let selected = project
    if (project.accessToken) {
      try {
        const response = await fetch(`${API_BASE_URL}/api/briefs/${encodeURIComponent(project.id)}`, {
          headers: { 'X-Project-Token': project.accessToken },
        })
        if (!response.ok) throw new Error('Could not retrieve the server copy.')
        const saved = await response.json()
        selected = { ...project, ...saved.data, id: saved.id, accessToken: project.accessToken }
      } catch (err) {
        setNotice(`Opened the browser copy. Server retrieval failed: ${err.message}`)
      }
    }
    setRequest(selected.request || '')
    setResult(selected.result || null)
    setBrief(selected.brief || {})
    setBriefEdits(selected.briefEdits || {})
    setDeliverables(selected.deliverables || [])
    setClientReply(selected.clientReply || '')
    setClientAnswers(selected.clientAnswers || {})
    setReviewConfirmed(false)
    setTimeout(() => reportRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 0)
  }
  const startNewProject = () => {
    setActiveProjectId(null); setActiveProjectToken(null); setRequest(''); setResult(null); setBrief({}); setBriefEdits({}); setDeliverables([]); setClientReply(''); setClientAnswers({})
    setError(''); setNotice(''); setReviewConfirmed(false)
    workspaceRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
  const deleteProject = async (id) => {
    const project = projects.find(item => item.id === id)
    if (project?.accessToken) {
      try {
        const response = await fetch(`${API_BASE_URL}/api/briefs/${encodeURIComponent(id)}`, {
          method: 'DELETE',
          headers: { 'X-Project-Token': project.accessToken },
        })
        if (!response.ok) throw new Error('Server deletion was not confirmed.')
      } catch (err) {
        setNotice(`Project was not deleted because server deletion failed: ${err.message}`)
        return
      }
    }
    setProjects(current => current.filter(item => item.id !== id))
    if (activeProjectId === id) {
      setActiveProjectId(null)
      setActiveProjectToken(null)
    }
    setNotice('Project and its saved version history were deleted.')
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
      setClientReply('')
      setClientAnswers({})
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

  const downloadProjectBackup = () => {
    if (!activeProjectId || !activeProjectToken) {
      setNotice('Save this project to the server before creating a cross-device backup.')
      return
    }
    const backup = {
      format: 'brief-lens-project-access',
      version: 1,
      project_id: activeProjectId,
      access_token: activeProjectToken,
      exported_at: new Date().toISOString(),
    }
    const url = URL.createObjectURL(new Blob([JSON.stringify(backup, null, 2)], { type: 'application/json' }))
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = 'brief-lens-private-project-access.json'
    document.body.appendChild(anchor)
    anchor.click()
    anchor.remove()
    URL.revokeObjectURL(url)
    setNotice('Private access backup downloaded. It contains a bearer token: store it securely and never share it publicly.')
  }

  const importProjectBackup = async (event) => {
    const file = event.target.files?.[0]
    if (!file) return
    try {
      const backup = JSON.parse(await file.text())
      if (backup.format !== 'brief-lens-project-access' || backup.version !== 1
        || typeof backup.project_id !== 'string' || typeof backup.access_token !== 'string') {
        throw new Error('This is not a supported BriefLens project access backup.')
      }
      const response = await fetch(`${API_BASE_URL}/api/briefs/${encodeURIComponent(backup.project_id)}`, {
        headers: { 'X-Project-Token': backup.access_token },
      })
      const data = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(data.detail || 'The project could not be retrieved.')
      const saved = data.data || {}
      const project = {
        id: data.id,
        accessToken: backup.access_token,
        title: String(saved.brief?.project_name || saved.brief?.project_title || saved.request || 'Imported project').slice(0, 55),
        savedAt: data.created_at,
        updatedAt: data.updated_at,
        ...saved,
      }
      setProjects(current => [project, ...current.filter(item => item.id !== project.id)])
      setActiveProjectId(data.id)
      setActiveProjectToken(backup.access_token)
      setRequest(saved.request || '')
      setResult(saved.result || null)
      setBrief(saved.brief || {})
      setBriefEdits(saved.briefEdits || {})
      setDeliverables(saved.deliverables || [])
      setClientReply(saved.clientReply || '')
      setClientAnswers(saved.clientAnswers || {})
      setNotice('Project imported from the private access backup.')
      setReviewConfirmed(false)
      setTimeout(() => reportRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 0)
    } catch (err) {
      setNotice(`Could not import project backup: ${err.message}`)
    } finally {
      event.target.value = ''
    }
  }

  const loadVersionHistory = async () => {
    if (!activeProjectId || !activeProjectToken) {
      setNotice('Save this project to the server before viewing version history.')
      return
    }
    try {
      const response = await fetch(`${API_BASE_URL}/api/briefs/${encodeURIComponent(activeProjectId)}/versions`, {
        headers: { 'X-Project-Token': activeProjectToken },
      })
      const data = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(data.detail || 'Could not load version history.')
      setVersionHistory(Array.isArray(data.versions) ? data.versions : [])
      setHistoryOpen(true)
    } catch (err) {
      setNotice(err.message)
    }
  }

  const restoreProjectVersion = async (version) => {
    if (!activeProjectId || !activeProjectToken) return
    if (!window.confirm(`Restore version ${version}? This creates a new version and keeps the existing history.`)) return
    try {
      const response = await fetch(`${API_BASE_URL}/api/briefs/${encodeURIComponent(activeProjectId)}/restore`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-Project-Token': activeProjectToken },
        body: JSON.stringify({ version }),
      })
      const data = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(data.detail || 'Could not restore that version.')
      const restored = data.data || {}
      setRequest(restored.request || '')
      setResult(restored.result || null)
      setBrief(restored.brief || {})
      setBriefEdits(restored.briefEdits || {})
      setDeliverables(restored.deliverables || [])
      setClientReply(restored.clientReply || '')
      setClientAnswers(restored.clientAnswers || {})
      setProjects(current => current.map(project => project.id === activeProjectId ? { ...project, ...restored } : project))
      setNotice(`Version ${version} restored as new version ${data.version}.`)
      await loadVersionHistory()
    } catch (err) {
      setNotice(err.message)
    }
  }

  const exportCalendarEvent = () => {
    const deadlineEvidence = (result?.requirements || []).filter(item =>
      item.status === 'Confirmed'
      && item.verification_status === 'quote_found'
      && /deadline|launch|completion|ready by/i.test(String(item.text || ''))
      && item.source_quote
    ).map(item => item.source_quote).join(' ')
    const dateMatch = deadlineEvidence.match(/\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}\s+[A-Za-z]+\s+\d{4}\b|\b[A-Za-z]+\s+\d{1,2},?\s+\d{4}\b/)
    if (!dateMatch) {
      setNotice('Calendar export requires a confirmed deadline with a year in its verified source quote. Relative or yearless dates are not exported.')
      return
    }
    const parsedDate = new Date(dateMatch[0])
    if (Number.isNaN(parsedDate.getTime())) {
      setNotice('The confirmed source date could not be parsed safely; no calendar event was created.')
      return
    }
    const start = parsedDate.toISOString().slice(0, 10).replaceAll('-', '')
    const endDate = new Date(parsedDate.getTime() + 24 * 60 * 60 * 1000)
    const end = endDate.toISOString().slice(0, 10).replaceAll('-', '')
    const escapeIcs = value => String(value || '')
      .replaceAll('\r\n', '\n')
      .replaceAll('\r', '\n')
      .replaceAll('\\', '\\\\')
      .replaceAll(';', '\\;')
      .replaceAll(',', '\\,')
      .replaceAll('\n', '\\n')
    const now = new Date().toISOString().replaceAll('-', '').replaceAll(':', '').replace(/\.\d{3}Z$/, 'Z')
    const title = escapeIcs('BriefLens project deadline: ' + (brief.project_name || brief.project_title || 'Project'))
    const description = escapeIcs('Confirmed deadline from verified source wording: ' + dateMatch[0] + '. Review the BriefLens brief and client agreement.')
    const ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//BriefLens//Project Deadline//EN', 'BEGIN:VEVENT', 'UID:' + crypto.randomUUID() + '@brief-lens', 'DTSTAMP:' + now, 'DTSTART;VALUE=DATE:' + start, 'DTEND;VALUE=DATE:' + end, 'SUMMARY:' + title, 'DESCRIPTION:' + description, 'END:VEVENT', 'END:VCALENDAR'].join('\r\n')
    const url = URL.createObjectURL(new Blob([ics], { type: 'text/calendar;charset=utf-8' }))
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = 'brief-lens-deadline.ics'
    document.body.appendChild(anchor)
    anchor.click()
    anchor.remove()
    URL.revokeObjectURL(url)
    setNotice('Calendar event exported from a verified, year-qualified source quote. Import the .ics file into your calendar.')
  }

  const exportTasksCsv = () => {
    if (!deliverables.length) {
      setNotice('There are no deliverables to export yet.')
      return
    }
    const rows = [
      ['Task', 'Description', 'Status', 'Source request'],
      ...deliverables.map(item => [item.item || '', item.desc || '', item.done ? 'Completed' : 'Pending review', result?.original_request || '']),
    ]
    const csv = rows.map(row => row.map(value => {
      const raw = String(value || '')
      const safe = /^[\\s]*[=+\\-@]/.test(raw) ? "'" + raw : raw
      return '"' + safe.replaceAll('"', '""') + '"'
    }).join(',')).join('\r\n')
    const blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = 'brief-lens-tasks.csv'
    document.body.appendChild(anchor)
    anchor.click()
    anchor.remove()
    URL.revokeObjectURL(url)
    setNotice('Task list exported as CSV.')
  }
  const exportProjectPdf = async () => {
    if (!result) return
    setNotice('Preparing your PDF export…')
    try {
      const payload = {
        request: result.original_request,
        result,
        brief,
        briefEdits,
        deliverables,
        clientReply,
        clientAnswers,
      }
      let id = activeProjectId
      let token = activeProjectToken
      const method = id && token ? 'PATCH' : 'POST'
      const saveResponse = await fetch(
        method === 'PATCH'
          ? `${API_BASE_URL}/api/briefs/${encodeURIComponent(id)}`
          : `${API_BASE_URL}/api/briefs`,
        {
          method,
          headers: {
            'Content-Type': 'application/json',
            ...(token ? { 'X-Project-Token': token } : {}),
          },
          body: JSON.stringify({ data: payload }),
        },
      )
      const saved = await saveResponse.json().catch(() => ({}))
      if (!saveResponse.ok) throw new Error(saved.detail || 'Save the project before exporting.')
      id = saved.id
      token = saved.access_token || token
      setActiveProjectId(id)
      setActiveProjectToken(token)
      setProjects(current => [{
        id, accessToken: token,
        title: String(brief.project_name || brief.project_title || result.original_request || 'Untitled project').slice(0, 55),
        savedAt: saved.created_at || new Date().toISOString(),
        updatedAt: saved.updated_at || new Date().toISOString(),
        ...payload,
      }, ...current.filter(item => item.id !== id)])
      const response = await fetch(`${API_BASE_URL}/api/briefs/${encodeURIComponent(id)}/export`, {
        headers: { 'X-Project-Token': token },
      })
      if (!response.ok) {
        const data = await response.json().catch(() => ({}))
        throw new Error(data.detail || 'PDF export failed.')
      }
      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      const anchor = document.createElement('a')
      anchor.href = url
      anchor.download = 'brief-lens-project.pdf'
      document.body.appendChild(anchor)
      anchor.click()
      anchor.remove()
      URL.revokeObjectURL(url)
      setNotice('PDF export generated.')
    } catch (err) {
      setNotice(`PDF export unavailable: ${err.message}`)
    }
  }

  const applyClientResponses = async () => {
    if (!result) return
    const entries = Object.entries(clientAnswers).map(([field, answer]) => [field, { ...answer, status: answer.status || 'resolved' }]).filter(([, answer]) =>
      (answer.status === 'resolved' && String(answer.text || '').trim()) || answer.status === 'unclear' || answer.status === 'not_applicable'
    )
    if (!entries.length) {
      setNotice('Add an answer and choose its resolution status for at least one open decision.')
      return
    }
    let conflicts = []
    let reconciliationWarning = ''
    if (clientReply.trim()) {
      try {
        const response = await fetch(`${API_BASE_URL}/api/briefs/reconcile`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ original_request: result.original_request, client_reply: clientReply.trim() }),
        })
        const data = await response.json().catch(() => ({}))
        if (!response.ok) throw new Error(data.detail || 'Conflict check failed.')
        conflicts = Array.isArray(data.conflicts) ? data.conflicts : []
      } catch (err) {
        reconciliationWarning = ` Conflict check unavailable: ${err.message}`
      }
    }
    const normalizeGap = value => String(value || '').replaceAll('_', ' ').toLowerCase()
    const matchesConflict = (conflict, item) =>
      normalizeGap(conflict.field) === normalizeGap(item.label || item.field)
      || normalizeGap(conflict.field) === normalizeGap(item.field)
    const conflictFields = new Set((result.missing_fields || []).filter(item =>
      conflicts.some(conflict => matchesConflict(conflict, item))
    ).map(item => item.field))
    const answerMap = new Map(entries)
    const mappedMissing = (result.missing_fields || []).map(item => {
      const answer = answerMap.get(item.field)
      const matchingConflict = conflicts.find(conflict => matchesConflict(conflict, item))
      if (!answer && !matchingConflict) return item
      return {
        ...item,
        resolution_status: matchingConflict ? 'unclear' : answer.status,
        client_answer: answer ? String(answer.text || '').trim() : item.client_answer || '',
        answer_provenance: 'Client follow-up manually entered by the project owner',
        ...(matchingConflict ? { conflict_reason: matchingConflict.reason } : {}),
      }
    })
    const newConflictGaps = conflicts
      .filter(conflict => !(result.missing_fields || []).some(item => matchesConflict(conflict, item)))
      .map(conflict => ({
        field: conflict.field,
        value: 'TBC',
        priority: 'high',
        resolution_status: 'unclear',
        client_answer: '',
        conflict_reason: conflict.reason,
        answer_provenance: 'Client follow-up conflict requires confirmation',
      }))
    const updatedMissing = [...mappedMissing, ...newConflictGaps]
    if (conflictFields.size) {
      setClientAnswers(current => Object.fromEntries(Object.entries(current).map(([field, answer]) => [
        field,
        conflictFields.has(field) ? { ...answer, status: 'unclear' } : answer,
      ])))
    }
    const resolvedCount = updatedMissing.filter(item => item.resolution_status === 'resolved' && item.client_answer).length
    const notApplicableCount = updatedMissing.filter(item => item.resolution_status === 'not_applicable').length
    const base = result.base_readiness_score || result.readiness_score || {}
    const baseRequirements = result.base_requirements || result.requirements || []
    const allConflicts = [...(result.followup_conflicts || []), ...conflicts]
    const newlyUnresolvedConfirmedCount = new Set(allConflicts.filter(conflict =>
      baseRequirements.some(requirement => {
        if (requirement.status !== 'Confirmed') return false
        const searchable = `${requirement.text || ''} ${requirement.source_quote || ''}`.toLowerCase()
        if (conflict.type === 'payment_policy') return /payment|checkout/i.test(searchable)
        if (conflict.type === 'deadline') return /deadline|launch|date/i.test(searchable)
        return searchable.includes(normalizeGap(conflict.field))
      })
    ).map(conflict => normalizeGap(conflict.field))).size
    const total = Math.max(0, Number(base.total_fields || 0) - notApplicableCount)
    const resolved = Math.min(total, Math.max(0, Number(base.resolved_fields || 0) - newlyUnresolvedConfirmedCount) + resolvedCount)
    const resolvedLabels = updatedMissing
      .filter(item => item.resolution_status === 'resolved' || item.resolution_status === 'not_applicable')
      .map(item => String(item.label || item.field).replaceAll('_', ' ').toLowerCase())
    const remainingBlockers = (result.critical_blockers || []).filter(blocker =>
      !resolvedLabels.some(label => String(blocker).toLowerCase().includes(label))
    )
    const updatedResult = {
      ...result,
      missing_fields: updatedMissing,
      base_readiness_score: base,
      base_requirements: baseRequirements,
      requirements: (result.requirements || []).map(requirement => {
        const searchable = `${requirement.text || ''} ${requirement.source_quote || ''}`.toLowerCase()
        const matchingConflict = conflicts.find(conflict => {
          if (conflict.type === 'payment_policy') return /payment|checkout/i.test(searchable)
          if (conflict.type === 'deadline') return /deadline|launch|date/i.test(searchable)
          return searchable.includes(normalizeGap(conflict.field))
        })
        return matchingConflict ? { ...requirement, status: 'Unclear', reason: matchingConflict.reason } : requirement
      }),
      critical_blockers: [...new Set([...remainingBlockers, ...conflicts.map(item => item.reason)])],
      followup_conflicts: allConflicts.filter((item, index, list) => list.findIndex(other => normalizeGap(other.field) === normalizeGap(item.field) && other.type === item.type) === index),
      client_questions: [
        ...(result.client_questions || []).filter(question =>
          !updatedMissing.some(item =>
            ['resolved', 'not_applicable'].includes(item.resolution_status)
            && normalizeGap(question.linked_gap).includes(normalizeGap(item.label || item.field))
          )
        ),
        ...conflicts.map(item => ({ question: item.question, priority: 'high', linked_gap: item.field })),
      ],
      client_responses: [
        ...(result.client_responses || []),
        {
          reply_text: clientReply.trim(),
          answers: entries.map(([field, answer]) => ({
            field,
            answer: String(answer.text || '').trim(),
            status: answer.status,
            provenance: 'Client follow-up manually entered by the project owner',
          })),
          conflicts,
          recorded_at: new Date().toISOString(),
        },
      ],
      readiness_score: {
        ...base,
        total_fields: total,
        resolved_fields: resolved,
        unresolved_fields: [...new Set([...(base.unresolved_fields || []).filter(field =>
          !resolvedLabels.includes(normalizeGap(field))
        ), ...allConflicts.map(item => item.field)])],
        critical_unresolved: [...new Set([...(base.critical_unresolved || []).filter(field =>
          !resolvedLabels.includes(normalizeGap(field))
        ), ...allConflicts.map(item => item.field)])],
        score: total ? Math.round((resolved / total) * 100) : 100,
      },
    }
    setResult(updatedResult)
    setReviewConfirmed(false)
    setNotice(`Client answers recorded separately from the original request. ${conflicts.length ? conflicts.length + ' conflict(s) detected; affected decisions remain unresolved.' : 'No supported payment/deadline conflict was detected.'}${reconciliationWarning} Review the updated decisions, then save the project to create a version snapshot.`)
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
    const missing = (result.missing_fields || []).filter(item => !['resolved', 'not_applicable'].includes(item.resolution_status)).map(item => `Missing: ${item.field} — ${item.value || 'TBC'} (${item.priority})`)
    const blockers = (result.critical_blockers || []).map(item => `Critical blocker: ${item}`)
    const outputs = deliverables.map(item => `Deliverable: [${item.done ? 'x' : ' '}] ${item.item} — ${item.desc}`)
    copyText([...requirements, ...missing, ...blockers, ...outputs].join('\n\n'), 'Checklist')
  }
  const copyQuestions = () => copyText((result.client_questions || []).filter(item => !(result.missing_fields || []).some(field => ['resolved', 'not_applicable'].includes(field.resolution_status) && String(item.linked_gap || '').replaceAll('_', ' ').toLowerCase().includes(String(field.label || field.field).replaceAll('_', ' ').toLowerCase()))).map((item, index) => `${index + 1}. [${item.priority}] ${item.question}\nLinked gap: ${item.linked_gap}`).join('\n\n'), 'Client questions')

  const requirements = result?.requirements || []
  const confirmed = requirements.filter(item => item.status === 'Confirmed')
  const unclear = requirements.filter(item => item.status !== 'Confirmed')
  const missing = (result?.missing_fields || []).filter(item => !['resolved', 'not_applicable'].includes(item.resolution_status))
  const questions = (result?.client_questions || []).filter(item => !(result?.missing_fields || []).some(field => field.resolution_status === 'resolved' && String(item.linked_gap || '').toLowerCase().includes(String(field.field || '').toLowerCase())))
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
        {syncedProjects.length > 0 && <section className="saved-projects panel" aria-label="Saved projects">
          <div className="saved-projects-head"><div><span className="field-label">YOUR LIBRARY</span><h3>Saved projects <span>{projects.length}</span></h3></div><button className="secondary-button" type="button" onClick={startNewProject}>＋ New project</button></div>
          <div className="saved-project-list">{syncedProjects.map(project => <article className="saved-project-row" key={project.id}><button className="saved-project-open" type="button" onClick={() => openProject(project)}><strong>{project.title}</strong><small>Updated {new Date(project.updatedAt || project.savedAt).toLocaleDateString()}</small></button><button className="saved-project-delete" type="button" aria-label={`Delete ${project.title}`} onClick={() => deleteProject(project.id)}>Delete</button></article>)}</div>
        </section>}
        <div className="backup-import panel">
          <label className="field-label" htmlFor="project-backup-import">IMPORT A PRIVATE PROJECT BACKUP</label>
          <input id="project-backup-import" type="file" accept="application/json,.json" onChange={importProjectBackup} />
          <p className="privacy-note">The backup contains a project access token. Only import files you trust, and keep the file private.</p>
        </div>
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
          <div className="report-title"><div><span className="section-kicker">YOUR ANALYSIS</span><h2>A clearer picture.</h2><p>Here’s what we found. Review the evidence and resolve open decisions before agreeing on scope.</p></div><div className="report-actions"><button className="secondary-button" type="button" onClick={saveProject}>Save project</button><button className="secondary-button" type="button" onClick={loadVersionHistory}>Version history</button><button className="secondary-button" type="button" onClick={downloadProjectBackup}>Download private backup</button><button className="secondary-button" type="button" onClick={exportProjectPdf}>Export PDF</button><button className="secondary-button" type="button" onClick={exportTasksCsv}>Export tasks CSV</button><button className="secondary-button" type="button" onClick={exportCalendarEvent}>Add deadline to calendar</button><button className="secondary-button" type="button" onClick={() => workspaceRef.current?.scrollIntoView({ behavior: "smooth", block: "start" })}>Back to workspace</button><span className="report-chip"><i /> Ready to review</span></div></div>
          {historyOpen && <section className="panel report-section" aria-label="Project version history">
            <div className="card-title"><div><h3>Version history</h3><p>Restoring a snapshot creates a new version; it does not erase later history.</p></div><button className="secondary-button" type="button" onClick={() => setHistoryOpen(false)}>Close</button></div>
            {versionHistory.length === 0 ? <p className="empty-state">No saved versions were found.</p> : versionHistory.map(item => (
              <div className="missing-row" key={item.version}>
                <div><strong>Version {item.version}</strong><span>{new Date(item.created_at).toLocaleString()}</span></div>
                <button className="secondary-button" type="button" onClick={() => restoreProjectVersion(item.version)}>Restore</button>
              </div>
            ))}
          </section>}
          <nav className="report-nav" aria-label="Jump to report section"><a href="#evidence">Evidence</a><a href="#decisions">Open decisions</a><a href="#deliverables">Deliverables</a><a href="#questions">Client questions</a><a href="#client-response">Client response</a><a href="#editable-brief">Editable brief</a></nav>
          <section className="source-card panel"><div className="card-title"><span className="number-tag">01</span><div><h3>Original request</h3><p>Your source of truth for this analysis</p></div></div><blockquote>{result.original_request}</blockquote></section>
          <section className="project-type-strip panel" aria-label="Detected project type"><span className="field-label">CHECKLIST USED</span><strong>{({ website: "Website", mobile_app: "Mobile application", general_software: "General software", ecommerce: "E-commerce / online store", restaurant_booking: "Restaurant booking", fitness_booking: "Fitness class booking", inventory_management: "Inventory management", dashboard: "Analytics dashboard", api: "API service", portal: "Client / customer portal", desktop_app: "Desktop application" })[result.project_type] || "General software"}</strong><span>Gap checks are selected for this project category.</span></section>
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
          <section className="panel report-section" id="client-response">
            <div className="card-title"><span className="number-tag">06</span><div><h3>Client response & decision updates</h3><p>Paste the client's reply, then map each answer to the open decision it resolves. These answers remain separate from the original request evidence.</p></div></div>
            <label className="brief-field"><span>Paste the client's reply</span><textarea rows={4} value={clientReply} onChange={event => setClientReply(event.target.value)} placeholder="Paste the client's email or message here. Then record the relevant answer against each open decision below." /></label>
            {(result.missing_fields || []).length === 0 ? <p className="empty-state">There are no open checklist fields to update.</p> : (result.missing_fields || []).map(item => (
              <div className="missing-row client-answer-row" key={item.field}>
                <div><strong>{item.field}</strong><span>{item.resolution_status === 'resolved' ? 'Resolved from client follow-up' : item.resolution_status === 'not_applicable' ? 'Marked not applicable' : item.resolution_status === 'unclear' ? 'Still unclear' : item.value || 'TBC'}</span>
                  <textarea rows={2} aria-label={`Client answer for ${item.field}`} value={clientAnswers[item.field]?.text || item.client_answer || ''} placeholder="Enter the client's answer for this decision" onChange={event => setClientAnswers(current => ({ ...current, [item.field]: { ...(current[item.field] || {}), text: event.target.value } }))} />
                  <select aria-label={`Resolution status for ${item.field}`} value={clientAnswers[item.field]?.status || item.resolution_status || 'resolved'} onChange={event => setClientAnswers(current => ({ ...current, [item.field]: { ...(current[item.field] || {}), status: event.target.value } }))}>
                    <option value="resolved">Resolved</option><option value="unclear">Still unclear</option><option value="not_applicable">Not applicable</option>
                  </select>
                </div>
                <span className="priority">{item.priority} priority</span>
              </div>
            ))}
            <button type="button" className="primary-button" onClick={applyClientResponses}>Apply client answers <span>→</span></button>
            {(result.client_responses || []).length > 0 && <p className="review-note">{result.client_responses.length} client response update(s) recorded. Original request quotes have not been changed.</p>}
          </section>
          <section className="panel brief-panel" id="editable-brief"><div className="card-title"><span className="number-tag">07</span><div><h3>Your editable project brief</h3><p>Make changes here before copying or sharing.</p></div></div>
            <div className="brief-fields">{Object.entries(brief).map(([key, value]) => <label className="brief-field" key={key}><span>{key.replaceAll('_', ' ')}{briefEdits[key] && <small className="edit-provenance">User-edited · not source-verified</small>}</span><textarea rows={2} value={value || ''} placeholder="TBC — confirm with the client" onChange={event => updateBriefField(key, event.target.value)} onBlur={event => syncEditedOverview(key, event.currentTarget.value)} /></label>)}</div>
            <div className="review-confirmation"><label htmlFor="review-confirmation"><input id="review-confirmation" type="checkbox" checked={reviewConfirmed} onChange={event => setReviewConfirmed(event.target.checked)} /> <span>I have reviewed the original request, source quotes, unresolved decisions, deliverables and client questions. I understand that edits are not verified against the source.</span></label></div>
            <div className="copy-actions"><button type="button" className="primary-button" onClick={copyBrief} disabled={!reviewConfirmed}>Copy edited brief <span>↗</span></button><button type="button" className="secondary-button" onClick={copyChecklist} disabled={!reviewConfirmed}>Copy checklist</button><button type="button" className="secondary-button" onClick={copyQuestions} disabled={!reviewConfirmed}>Copy questions</button></div>
            <p className="review-note">Confirming review enables copying; it does not make AI output an agreed project specification. Obtain client agreement separately.</p>
          </section>
          <div className="report-end"><span>BRIEFLENS · PROJECT CLARITY WORKSPACE</span><button className="text-button" type="button" onClick={startNewProject}>＋ Start a new project</button></div>
        </div>
      )}
      <footer className="footer"><a className="footer-brand" href="#"><img src="/brief-lens-mark.svg" alt="" /> Brief<span>Lens</span></a><span>Clearer briefs. Better beginnings.</span><a href="#workspace">Back to workspace ↑</a></footer>
    </main>
  )
}
export default App
