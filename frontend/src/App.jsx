import { useEffect, useMemo, useRef, useState } from 'react'
import './App.css'
import { readStoredDraft, readStoredProjects, readStoredValue, writeStoredValue } from './storage.js'

const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')
const SAMPLE_REQUEST = 'Need a website for my bakery, modern look, online orders, by next month.'


function describeVersionChange(item, newerItem) {
  const data = item?.data || {}
  const newer = newerItem?.data || null
  const result = data.result || {}
  const request = data.request || result.original_request || ''
  const changes = []

  if (!newer) {
    changes.push('Initial saved project snapshot')
    if (request) changes.push('Original project request recorded')
    const count = Array.isArray(result.requirements) ? result.requirements.length : 0
    if (count) changes.push(`${count} extracted requirements`)
    return changes.slice(0, 3)
  }

  const oldBrief = data.brief || {}
  const newBrief = newer.brief || {}
  const changedFields = [...new Set([...Object.keys(oldBrief), ...Object.keys(newBrief)])]
    .filter(key => String(oldBrief[key] ?? '') !== String(newBrief[key] ?? ''))
  if (changedFields.length) changes.push(`Brief fields changed: ${changedFields.slice(0, 2).map(key => key.replaceAll('_', ' ')).join(', ')}${changedFields.length > 2 ? ` +${changedFields.length - 2} more` : ''}`)

  const oldMissing = new Set((result.missing_fields || []).map(field => String(field.field || field)))
  const newMissing = new Set(((newer.result || {}).missing_fields || []).map(field => String(field.field || field)))
  const resolved = [...oldMissing].filter(field => !newMissing.has(field))
  const newlyMissing = [...newMissing].filter(field => !oldMissing.has(field))
  if (resolved.length) changes.push(`Open decisions resolved: ${resolved.slice(0, 2).join(', ')}`)
  if (newlyMissing.length) changes.push(`New open decisions: ${newlyMissing.slice(0, 2).join(', ')}`)

  const oldResponses = Array.isArray(data.client_responses) ? data.client_responses.length : 0
  const newResponses = Array.isArray(newer.client_responses) ? newer.client_responses.length : 0
  if (newResponses > oldResponses) changes.push(`${newResponses - oldResponses} client reply recorded${newResponses - oldResponses > 1 ? 's' : ''}`)

  const oldDeliverables = Array.isArray(data.deliverables) ? data.deliverables : []
  const newDeliverables = Array.isArray(newer.deliverables) ? newer.deliverables : []
  const completed = newDeliverables.filter(entry => entry.done).length - oldDeliverables.filter(entry => entry.done).length
  if (completed) changes.push(`${Math.abs(completed)} deliverable checkbox${Math.abs(completed) > 1 ? 'es' : ''} ${completed > 0 ? 'completed' : 'reopened'}`)

  return changes.length ? changes.slice(0, 3) : ['Saved snapshot — no major field changes detected']
}

function getVersionTitle(item, olderItem, index) {
  if (!olderItem) return 'Initial project brief'
  const current = item?.data || {}
  const older = olderItem?.data || {}
  const currentResponses = Array.isArray(current.client_responses) ? current.client_responses.length : 0
  const olderResponses = Array.isArray(older.client_responses) ? older.client_responses.length : 0
  if (currentResponses > olderResponses) return 'Client reply added'

  const currentBrief = current.brief || {}
  const olderBrief = older.brief || {}
  const changedFields = [...new Set([...Object.keys(currentBrief), ...Object.keys(olderBrief)])]
    .filter(key => String(currentBrief[key] ?? '') !== String(olderBrief[key] ?? ''))
  if (changedFields.length) return 'Project details updated'

  const currentDeliverables = Array.isArray(current.deliverables) ? current.deliverables : []
  const olderDeliverables = Array.isArray(older.deliverables) ? older.deliverables : []
  if (JSON.stringify(currentDeliverables) !== JSON.stringify(olderDeliverables)) return 'Deliverables updated'

  const currentMissing = new Set(((current.result || {}).missing_fields || []).map(field => String(field.field || field)))
  const olderMissing = new Set(((older.result || {}).missing_fields || []).map(field => String(field.field || field)))
  if ([...olderMissing].some(field => !currentMissing.has(field))) return 'Project requirements clarified'
  if (index === 0) return 'Latest saved changes'
  return 'Project saved'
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
  const [localDraftStatus, setLocalDraftStatus] = useState('Checking this browser’s draft storage…')
  const [request, setRequest] = useState(draft.request || '')
  const [result, setResult] = useState(draft.result || null)
  const [brief, setBrief] = useState(draft.brief || {})
  const [briefEdits, setBriefEdits] = useState(draft.briefEdits || {})
  const [deliverables, setDeliverables] = useState(Array.isArray(draft.deliverables) ? draft.deliverables : [])
  const [loading, setLoading] = useState(false)
  const [analysisElapsed, setAnalysisElapsed] = useState(0)
  const [analysisStage, setAnalysisStage] = useState('accepted')
  const [analysisStageMessage, setAnalysisStageMessage] = useState('Request received. Preparing the analysis workflow.')
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [saveFeedback, setSaveFeedback] = useState('')
  const [saveFeedbackType, setSaveFeedbackType] = useState('info')
  const [savingProject, setSavingProject] = useState(false)
  const [openingProjectId, setOpeningProjectId] = useState(null)
  const [restoringVersion, setRestoringVersion] = useState(null)
  const [reconcilingAnswers, setReconcilingAnswers] = useState({})
  const [exportingPdf, setExportingPdf] = useState(false)
  const [clientAnswers, setClientAnswers] = useState({})
  const [conflictReply, setConflictReply] = useState('')
  const [conflictQuestion, setConflictQuestion] = useState('')
  const [conflictReport, setConflictReport] = useState('')
  const [conflictReviewLoading, setConflictReviewLoading] = useState(false)
  const [conflictReviewError, setConflictReviewError] = useState('')
  const [reconciliationFeedback, setReconciliationFeedback] = useState({})
  const [reviewConfirmed, setReviewConfirmed] = useState(false)
  const [projects, setProjects] = useState(readStoredProjects)
  const [projectVersions, setProjectVersions] = useState([])
  const [versionsLoading, setVersionsLoading] = useState(false)
  const [activeProjectId, setActiveProjectId] = useState(draft.activeProjectId || null)
  const reportRef = useRef(null)
  const workspaceRef = useRef(null)
  const openProjectRequestRef = useRef(0)
  useEffect(() => {
    if (!loading) {
      setAnalysisElapsed(0)
      return undefined
    }
    const startedAt = Date.now()
    const timer = window.setInterval(() => {
      setAnalysisElapsed(Math.floor((Date.now() - startedAt) / 1000))
    }, 1000)
    return () => window.clearInterval(timer)
  }, [loading])

  const cancelPendingProjectOpen = () => {
    openProjectRequestRef.current += 1
    setOpeningProjectId(null)
  }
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
    const saved = writeStoredValue('brief-lens-current-draft', JSON.stringify({
      request,
      result,
      brief,
      briefEdits,
      deliverables,
      activeProjectId,
    }))
    setLocalDraftStatus(saved
      ? 'Draft autosaved on this device'
      : 'This browser could not save the local draft. Save to cloud or copy your work before leaving.')
  }, [request, result, brief, briefEdits, deliverables, activeProjectId])
  const saveProject = async () => {
    if (!result || savingProject) return
    cancelPendingProjectOpen()
    setSavingProject(true)
    setSaveFeedback('Saving project…')
    setSaveFeedbackType('info')
    const id = activeProjectId || crypto.randomUUID()
    const existing = projects.find(item => item.id === id)
    const title = String(brief.project_name || brief.project_title || result.original_request || 'Untitled project').trim().slice(0, 55)
    const payload = { request: result.original_request, result, brief, briefEdits, deliverables }
    const project = { id, title, savedAt: existing?.savedAt || new Date().toISOString(), updatedAt: new Date().toISOString(), ...payload, remoteId: existing?.remoteId, accessToken: existing?.accessToken }
    try {
      let response = await fetch(existing?.remoteId ? `${API_BASE_URL}/api/briefs/${existing.remoteId}` : `${API_BASE_URL}/api/briefs`, {
        method: existing?.remoteId ? 'PATCH' : 'POST',
        headers: { 'Content-Type': 'application/json', ...(existing?.accessToken ? { 'X-Project-Token': existing.accessToken } : {}) },
        body: JSON.stringify({ data: payload, expected_version: existing?.version }),
      })
      // A browser workspace may contain a cloud ID from another backend.
      // If that record is absent here, create a fresh cloud record instead.
      if (response.status === 404 && existing?.remoteId) {
        response = await fetch(`${API_BASE_URL}/api/briefs`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ data: payload }),
        })
      }
      const data = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(data.detail || `Save request failed (HTTP ${response.status}).`)
      if (!data.id && !existing?.remoteId) throw new Error('The server response did not include a project ID.')
      project.remoteId = data.id || existing.remoteId
      project.accessToken = data.access_token || existing.accessToken
      project.version = data.version
      setSaveFeedback('Saved to cloud and this browser.')
      setSaveFeedbackType('success')
      setNotice('Project saved to cloud and this browser.')
    } catch (err) {
      setSaveFeedback(`Cloud save failed: ${err.message} A browser copy was kept on this device only.`)
      setSaveFeedbackType('error')
      setNotice(`Cloud save failed: ${err.message} Your browser copy is preserved.`)
    } finally {
      setProjects(current => [project, ...current.filter(item => item.id !== id)])
      setActiveProjectId(id)
      setSavingProject(false)
    }
  }
  const openProject = async (project) => {
    if (openingProjectId) return
    const requestId = ++openProjectRequestRef.current
    setOpeningProjectId(project.id)
    let selected = project
    try {
      if (project.remoteId && project.accessToken) {
        try {
          const response = await fetch(`${API_BASE_URL}/api/briefs/${project.remoteId}`, { headers: { 'X-Project-Token': project.accessToken } })
          const data = await response.json().catch(() => ({}))
          if (!response.ok) throw new Error(data.detail || 'Could not retrieve cloud project.')
          selected = { ...project, ...data.data, version: data.version }
          setProjects(current => current.map(item => item.id === project.id ? { ...item, version: data.version } : item))
        } catch (err) {
          if (requestId === openProjectRequestRef.current) {
            setNotice(`Opened browser copy: ${err.message}`)
          }
        }
      }
      // A newer workspace action (for example, Start a new project) cancels
      // this pending open so its late response cannot overwrite newer state.
      if (requestId !== openProjectRequestRef.current) return
      setActiveProjectId(project.id)
      setRequest(selected.request || '')
      setResult(selected.result || null)
      setBrief(selected.brief || {})
      setBriefEdits(selected.briefEdits || {})
      setDeliverables(selected.deliverables || [])
      setConflictReply(''); setConflictQuestion(''); setConflictReport(''); setConflictReviewError('')
      setReviewConfirmed(false)
      setTimeout(() => reportRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 0)
    } finally {
      if (requestId === openProjectRequestRef.current) setOpeningProjectId(null)
    }
  }

  const startNewProject = () => {
    // Invalidate any pending cloud-project fetch before clearing the workspace.
    cancelPendingProjectOpen()
    setActiveProjectId(null); setRequest(''); setResult(null); setBrief({}); setBriefEdits({}); setDeliverables([])
    setConflictReply(''); setConflictQuestion(''); setConflictReport(''); setConflictReviewError('')
    setError(''); setNotice(''); setReviewConfirmed(false)
    workspaceRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
  const deleteProject = async (id) => {
    if (openingProjectId === id) cancelPendingProjectOpen()
    const project = projects.find(item => item.id === id)
    if (project?.remoteId && project?.accessToken) {
      try {
        const response = await fetch(`${API_BASE_URL}/api/briefs/${project.remoteId}`, { method: 'DELETE', headers: { 'X-Project-Token': project.accessToken } })
        if (!response.ok) throw new Error('Cloud delete failed.')
      } catch (err) {
        setNotice(`${err.message} The browser copy was kept.`)
        return
      }
    }
    setProjects(current => current.filter(project => project.id !== id))
    if (activeProjectId === id) setActiveProjectId(null)
  }

  const activeSavedProject = projects.find(project => project.id === activeProjectId && project.remoteId && project.accessToken)

  const loadProjectVersions = async () => {
    if (!activeSavedProject) return
    setVersionsLoading(true)
    try {
      const response = await fetch(`${API_BASE_URL}/api/briefs/${activeSavedProject.remoteId}/versions`, { headers: { 'X-Project-Token': activeSavedProject.accessToken } })
      const data = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(data.detail || 'Could not load version history.')
      setProjectVersions(Array.isArray(data.versions) ? data.versions : [])
      setNotice('Version history loaded.')
    } catch (err) {
      setNotice(err.message || 'Could not load version history.')
    } finally {
      setVersionsLoading(false)
    }
  }

  const restoreProjectVersion = async (version) => {
    if (!activeSavedProject || restoringVersion !== null) return
    cancelPendingProjectOpen()
    setRestoringVersion(version)
    try {
      const response = await fetch(`${API_BASE_URL}/api/briefs/${activeSavedProject.remoteId}/restore`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-Project-Token': activeSavedProject.accessToken },
        body: JSON.stringify({ version }),
      })
      const data = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(data.detail || 'Could not restore this version.')
      const restored = data.data || {}
      setRequest(restored.request || '')
      setResult(restored.result || null)
      setBrief(restored.brief || {})
      setBriefEdits(restored.briefEdits || {})
      setDeliverables(restored.deliverables || [])
      // The restore endpoint writes a new current snapshot and returns its
      // version. Keep the browser's version token in sync so the next save
      // does not incorrectly conflict against the pre-restore version.
      setProjects(current => current.map(project => project.id === activeProjectId
        ? { ...project, ...restored, version: data.version, updatedAt: data.updated_at || new Date().toISOString() }
        : project))
      setProjectVersions([])
      setNotice(`Restored version ${version} as current version ${data.version}.`)
      setReviewConfirmed(false)
    } catch (err) {
      setNotice(err.message || 'Could not restore this version.')
    } finally {
      setRestoringVersion(null)
    }
  }
  const submitClientAnswer = async (item, index) => {
    const answer = String(clientAnswers[index] || '').trim()
    if (reconcilingAnswers[index]) return
    if (!answer) {
      setReconciliationFeedback(current => ({ ...current, [index]: { type: 'error', message: 'Enter the client’s answer first.' } }))
      return
    }
    if (!activeSavedProject) {
      setReconciliationFeedback(current => ({ ...current, [index]: { type: 'error', message: 'Save this project to the cloud first. Then you can reconcile the reply and create a version snapshot.' } }))
      return
    }
    cancelPendingProjectOpen()
    setReconcilingAnswers(current => ({ ...current, [index]: true }))
    setReconciliationFeedback(current => ({ ...current, [index]: { type: 'info', message: 'Reconciling the linked field…' } }))
    try {
      const response = await fetch(`${API_BASE_URL}/api/briefs/${activeSavedProject.remoteId}/reconcile`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-Project-Token': activeSavedProject.accessToken },
        body: JSON.stringify({ linked_gap: item.linked_gap, question: item.question, answer }),
      })
      const data = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(data.detail || 'Could not reconcile this client reply.')
      setBrief(data.data.brief || {})
      setResult(data.data.result || result)
      setProjects(current => current.map(project => project.id === activeProjectId ? { ...project, ...data.data, version: data.version } : project))
      setProjectVersions([])
      setClientAnswers(current => ({ ...current, [index]: '' }))
      setReconciliationFeedback(current => ({
        ...current,
        [index]: { type: 'success', before: data.reconciliation.before, after: data.reconciliation.after, field: data.reconciliation.field, version: data.version },
      }))
      setNotice(`Client reply reconciled. Version ${data.version} was saved.`)
      setReviewConfirmed(false)
    } catch (err) {
      setReconciliationFeedback(current => ({ ...current, [index]: { type: 'error', message: err.message || 'Could not reconcile this client reply.' } }))
    } finally {
      setReconcilingAnswers(current => ({ ...current, [index]: false }))
    }
  }
  const exportProjectPdf = async () => {
    if (!activeSavedProject || exportingPdf) return
    setExportingPdf(true)
    try {
      // Persist the exact visible workspace state before exporting, so the PDF
      // cannot silently lag behind edits or deliverable checkbox changes.
      const payload = { request: result?.original_request || request, result, brief, briefEdits, deliverables }
      const headers = { 'Content-Type': 'application/json', 'X-Project-Token': activeSavedProject.accessToken }
      const saveResponse = await fetch(`${API_BASE_URL}/api/briefs/${activeSavedProject.remoteId}`, {
        method: 'PATCH',
        headers,
        body: JSON.stringify({ data: payload, expected_version: activeSavedProject.version }),
      })
      const savedData = await saveResponse.json().catch(() => ({}))
      if (!saveResponse.ok) throw new Error(savedData.detail || 'Could not save the latest edits before PDF export.')
      setProjects(current => current.map(project => project.id === activeProjectId
        ? { ...project, ...payload, version: savedData.version, updatedAt: new Date().toISOString() }
        : project))

      const response = await fetch(`${API_BASE_URL}/api/briefs/${activeSavedProject.remoteId}/export`, {
        headers: { 'X-Project-Token': activeSavedProject.accessToken },
      })
      if (!response.ok) {
        const data = await response.json().catch(() => ({}))
        throw new Error(data.detail || 'PDF export failed.')
      }
      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = 'brief-lens-project.pdf'
      document.body.appendChild(link)
      link.click()
      link.remove()
      URL.revokeObjectURL(url)
      setNotice('Latest edits saved and PDF export downloaded.')
    } catch (err) {
      setNotice(err.message || 'PDF export failed.')
    } finally {
      setExportingPdf(false)
    }
  }
  const originalRequest = result?.original_request

  useEffect(() => {
    if (originalRequest) reportRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }, [originalRequest])

  const reviewClientReply = async () => {
    const originalBrief = String(result?.original_request || '').trim()
    const clientReply = conflictReply.trim()
    if (!originalBrief || !clientReply) {
      setConflictReviewError('Add the client’s later reply before running the conflict check.')
      return
    }

    setConflictReviewLoading(true)
    setConflictReviewError('')
    setConflictReport('')
    try {
      const response = await fetch(`${API_BASE_URL}/api/conflict-review`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          original_brief: originalBrief,
          client_reply: clientReply,
          reviewer_question: conflictQuestion.trim() || null,
        }),
      })
      const data = await response.json().catch(() => ({}))
      if (!response.ok) {
        throw new Error(data.detail || 'The conflict reviewer is currently unavailable. Try again later.')
      }
      if (data.human_review_required !== true) {
        throw new Error('The conflict review did not include the required human-review safeguard.')
      }
      if (typeof data.report !== 'string' || !data.report.trim()) {
        throw new Error('The conflict reviewer returned an invalid report.')
      }
      setConflictReport(data.report)
    } catch (err) {
      setConflictReviewError(err.message || 'Could not reach the conflict reviewer.')
    } finally {
      setConflictReviewLoading(false)
    }
  }

  const analyzeBrief = async (event) => {
    event.preventDefault()
    cancelPendingProjectOpen()
    if (request.trim().length < 10) {
      setError('Please enter at least 10 characters describing your project.')
      return
    }
    setLoading(true)
    setAnalysisStage('accepted')
    setAnalysisStageMessage('Request received. Preparing the analysis workflow.')
    setError('')
    setNotice('')
    setReviewConfirmed(false)
    // Keep the previous report visible if a retry fails during a provider outage.
    try {
      const response = await fetch(`${API_BASE_URL}/api/briefs/analyze/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Accept: 'text/event-stream' },
        body: JSON.stringify({ original_request: request.trim() }),
      })
      if (!response.ok) {
        const data = await response.json().catch(() => ({}))
        throw new Error(typeof data.detail === 'string' ? data.detail : 'Analysis failed. Please try again.')
      }
      if (!response.body) throw new Error('Live analysis streaming is not supported by this connection. Please retry.')
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let analysisResult = null
      let streamError = null
      const handleFrame = (frame) => {
        let eventName = 'message'
        const dataLines = []
        frame.split(/\r?\n/).forEach(line => {
          if (line.startsWith('event:')) eventName = line.slice(6).trim()
          else if (line.startsWith('data:')) dataLines.push(line.slice(5).trim())
        })
        if (!dataLines.length) return
        const payload = JSON.parse(dataLines.join('\n'))
        if (eventName === 'progress') {
          setAnalysisStage(payload.stage || 'accepted')
          setAnalysisStageMessage(payload.message || 'Analysis is progressing.')
        } else if (eventName === 'result') {
          analysisResult = payload
        } else if (eventName === 'error') {
          streamError = new Error(payload.message || 'Analysis failed. Please try again.')
        }
      }
      while (true) {
        const { value, done } = await reader.read()
        buffer += decoder.decode(value || new Uint8Array(), { stream: !done })
        const frames = buffer.split(/\r?\n\r?\n/)
        buffer = frames.pop() || ''
        frames.forEach(handleFrame)
        if (done) break
      }
      if (buffer.trim()) handleFrame(buffer)
      if (streamError) throw streamError
      if (!analysisResult || typeof analysisResult !== 'object' || Array.isArray(analysisResult)) {
        throw new Error('The analysis stream ended without a complete report. Please try again.')
      }
      setAnalysisStage('complete')
      setAnalysisStageMessage('Evidence checks and report preparation are complete.')
      setResult({
        ...analysisResult,
        requirements: Array.isArray(analysisResult.requirements) ? analysisResult.requirements : [],
        missing_fields: Array.isArray(analysisResult.missing_fields) ? analysisResult.missing_fields : [],
        critical_blockers: Array.isArray(analysisResult.critical_blockers) ? analysisResult.critical_blockers : [],
        client_questions: Array.isArray(analysisResult.client_questions) ? analysisResult.client_questions : [],
      })
      setBrief(analysisResult.brief && typeof analysisResult.brief === 'object' && !Array.isArray(analysisResult.brief) ? analysisResult.brief : {})
      setBriefEdits({})
      setDeliverables((Array.isArray(analysisResult.deliverables) ? analysisResult.deliverables : []).map((item, index) => ({ ...item, id: index, done: false })))
      setConflictReply('')
      setConflictQuestion('')
      setConflictReport('')
      setConflictReviewError('')
      setConflictReply(''); setConflictQuestion(''); setConflictReport(''); setConflictReviewError('')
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
  const formatEditableBrief = () =>
    Object.entries(brief).map(([key, value]) =>
      `${key.replaceAll('_', ' ')}: ${value || 'TBC'}${briefEdits[key] ? '\n[User-edited; not verified against the original request]' : ''}`
    ).join('\n\n')

  const copyBrief = () =>
    copyText(formatEditableBrief(), 'Project brief')

  const copyChecklist = () => {
    const requirements = (result.requirements || []).map(item =>
      `${item.status}: ${item.text}\nSource: ${item.source_quote || 'Not provided'}${item.reason ? `\nReason: ${item.reason}` : ''}`
    )
    const missing = (result.missing_fields || []).map(item =>
      `Missing: ${item.field} - ${item.value || 'TBC'} (${item.priority})`
    )
    const blockers = (result.critical_blockers || []).map(item =>
      `Critical blocker: ${item}`
    )
    const outputs = deliverables.map(item =>
      `Deliverable: [${item.done ? 'x' : ' '}] ${item.item} - ${item.desc}`
    )

    const editedBrief = [
      'CURRENT EDITABLE BRIEF',
      'These are the latest workspace values. User-edited fields are not verified against the original request.',
      formatEditableBrief(),
    ].join('\n\n')

    copyText(
      [...requirements, ...missing, ...blockers, ...outputs, editedBrief].join('\n\n'),
      'Checklist'
    )
  }

  const copyQuestions = () => {
    const clientQuestions = (result.client_questions || []).map((item, index) =>
      `${index + 1}. [${item.priority}] ${item.question}\nLinked gap: ${item.linked_gap}\nStatus: ${item.answered ? 'Answered' : 'Awaiting client reply'}${item.answered ? `\nClient answer: ${item.answer || 'No answer recorded'}` : ''}`
    )

    const editedBrief = [
      'CURRENT EDITABLE BRIEF',
      'These are the latest workspace values. User-edited fields are not verified against the original request.',
      formatEditableBrief(),
    ].join('\n\n')

    copyText(
      [...clientQuestions, editedBrief].join('\n\n'),
      'Client questions'
    )
  }
  const requirements = result?.requirements || []
  const confirmed = requirements.filter(item => item.status === 'Confirmed')
  const unclear = requirements.filter(item => item.status !== 'Confirmed')
  const missing = result?.missing_fields || []
  const questions = result?.client_questions || []
  const blockers = result?.critical_blockers || []
  const readiness = result?.readiness_score || null

  return (
    <main className="app-shell">
      <a className="skip-link" href="#workspace">Skip to workspace</a>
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
          <div className="saved-project-list">{syncedProjects.map(project => <article className="saved-project-row" key={project.id}><button className="saved-project-open" type="button" onClick={() => openProject(project)} disabled={Boolean(openingProjectId)} aria-busy={openingProjectId === project.id}><strong>{openingProjectId === project.id ? "Opening…" : project.title}</strong><small>Updated {new Date(project.updatedAt || project.savedAt).toLocaleDateString()}</small></button><button className="saved-project-delete" type="button" aria-label={`Delete ${project.title}`} onClick={() => deleteProject(project.id)}>Delete</button></article>)}</div>
        </section>}
        <div className="input-panel panel">
          <div className="panel-heading"><div><span className="field-label">PROJECT REQUEST</span><h3>What does the client need?</h3></div><button className="sample-button" type="button" onClick={() => { setRequest(SAMPLE_REQUEST); setError('') }}>Try a sample <span>↗</span></button></div>
          <form onSubmit={analyzeBrief}>
            <label className="sr-only" htmlFor="project-request">Client project request</label>
            <textarea id="project-request" value={request} onChange={event => setRequest(event.target.value)} placeholder="Paste an email, message or rough project description…\n\nThe more original detail you include, the better the evidence trail." minLength={10} maxLength={10000} required aria-describedby="input-help" />
            <div className="input-meta"><span id="input-help"><span className="meta-check">✓</span> Keep the original wording for better source verification.<span className={`local-draft-status ${localDraftStatus.startsWith('This browser could not save') ? 'is-error' : ''}`} role="status" aria-live="polite">{localDraftStatus}</span></span><span className={request.length > 9500 ? 'count near-limit' : 'count'} aria-label={`${request.length} of 10,000 characters`}>{request.length.toLocaleString()} <span>/ 10,000</span></span></div>
            <div className="form-footer"><p className="privacy-note"><span>ⓘ</span> Processed using Gemini AI, with Groq as an optional fallback when configured. Avoid including sensitive personal or confidential information.</p><button className="primary-button" type="submit" disabled={loading || request.trim().length < 10}>{loading ? <><span className="spinner" /> Analysing…</> : <>Analyse my brief <span aria-hidden="true">→</span></>}</button></div>
          </form>
          {error && <div className="feedback error" role="alert">{error}</div>}
          {notice && <div className="feedback success" role="status">{notice}</div>}
          {loading && <section className="analysis-live-panel" role="status" aria-live="polite" aria-label="BriefLens analysis in progress">
            <div className="analysis-live-topline"><div className="analysis-live-brand"><span className="analysis-live-mark"><span /></span><div><span className="field-label">BRIEFLENS INTELLIGENCE</span><strong>Live analysis workspace</strong></div></div><span className="analysis-live-status"><i /> ANALYSIS RUNNING</span></div>
            <div className="analysis-live-hero"><div><span className="analysis-live-eyebrow">YOUR BRIEF IS BEING REVIEWED</span><h3>Turning your request<br/>into a clear project plan.</h3><p>BriefLens is processing your source request and preparing an evidence-led analysis. You can follow the workflow below.</p></div><div className="analysis-live-clock"><span className="analysis-live-clock-ring"><strong>{Math.floor(analysisElapsed / 60)}:{String(analysisElapsed % 60).padStart(2, '0')}</strong></span><small>ELAPSED TIME</small></div></div>
            <div className="analysis-live-progress-head"><strong>Live analysis workflow</strong><span>Backend-reported progress</span></div>
            <div className="analysis-live-track"><i style={{ width: ({accepted: '8%', understanding: '16%', provider: '34%', response: '50%', validation: '63%', evidence: '78%', finalizing: '91%', complete: '100%'})[analysisStage] || '12%' }} /></div>
            <div className="analysis-live-current" aria-live="polite"><span className="analysis-live-current-dot" /><span><strong>{analysisStageMessage}</strong><small>Updates are sent by the analysis service as each processing milestone is reached.</small></span></div>
            <div className="analysis-live-stages">
              {[
                {id:'understanding',title:'Understand the request',desc:'Classify the project and select its checklist.'},
                {id:'provider',title:'Extract requirements',desc:'Generate structured requirements, deliverables and brief details.'},
                {id:'validation',title:'Validate the response',desc:'Check the response structure and required fields.'},
                {id:'evidence',title:'Verify source evidence',desc:'Match requirement statements against exact source wording.'},
                {id:'finalizing',title:'Resolve gaps and conflicts',desc:'Apply deterministic checks and prioritise client questions.'},
                {id:'complete',title:'Prepare the project report',desc:'Calculate readiness and assemble the final result.'},
              ].map((stage,index) => {
                const order=['accepted','understanding','provider','response','validation','evidence','finalizing','complete']
                const current=order.indexOf(analysisStage)
                const stageOrder=order.indexOf(stage.id)
                const done=analysisStage==='complete'||(current>=0&&stageOrder<current)
                const active=stage.id===analysisStage || (stage.id==='understanding'&&analysisStage==='accepted') || (stage.id==='validation'&&analysisStage==='response')
                return <article className={`analysis-stage ${done?'is-received':active?'is-active':''}`} key={stage.id}>
                  <span className="analysis-stage-index">{done?<svg viewBox="0 0 20 20" aria-hidden="true"><path d="m5 10 3 3 7-7"/></svg>:active?<span className="analysis-stage-spinner"/>:String(index+1).padStart(2,'0')}</span>
                  <div><strong>{stage.title}</strong><p>{stage.desc}</p></div>
                  <span className="analysis-stage-state">{done?'COMPLETE':active?'ACTIVE':'QUEUED'}</span>
                </article>
              })}
            </div>
            <div className="analysis-live-footer"><span className="analysis-live-shield">✓</span><span><strong>Evidence-first by design</strong><small>Source quotes are verified and missing details remain unresolved rather than being invented.</small></span><span className="analysis-live-footer-note">Live milestones reflect backend events, not generated reasoning text.</span></div>
          </section>}
        </div>
      </section>

      {result && (
        <section className="report" aria-labelledby="report-heading" ref={reportRef}>
          <div className="report-title"><div><span className="section-kicker">YOUR ANALYSIS</span><h2 id="report-heading">A clearer picture.</h2><p>Here’s what we found. Review the evidence and resolve open decisions before agreeing on scope.</p></div><div className="report-actions"><button className="secondary-button" type="button" onClick={saveProject} disabled={savingProject}>{savingProject ? 'Saving…' : 'Save project'}</button>{activeSavedProject && <><button className="secondary-button" type="button" onClick={exportProjectPdf} disabled={exportingPdf} aria-busy={exportingPdf}>{exportingPdf ? "Exporting…" : "Export PDF"}</button><button className="secondary-button" type="button" onClick={loadProjectVersions} disabled={versionsLoading}>{versionsLoading ? 'Loading history…' : 'Version history'}</button></>}<button className="secondary-button" type="button" onClick={() => workspaceRef.current?.scrollIntoView({ behavior: "smooth", block: "start" })}>Back to workspace</button><span className="report-chip"><i /> Ready to review</span></div></div>
          {projectVersions.length > 0 && <section className="panel saved-projects" aria-label="Project version history"><div className="saved-projects-head"><div><span className="field-label">CLOUD HISTORY</span><h3>Saved versions <span>{projectVersions.length}</span></h3><p className="version-history-help">Each entry is a saved snapshot. The summary compares it with the next newer version.</p></div><button className="secondary-button" type="button" onClick={() => setProjectVersions([])}>Close</button></div><div className="saved-project-list">{projectVersions.map((item, index) => <article className="saved-project-row version-history-row" key={item.version}><div className="version-history-detail"><div className="version-history-title"><strong>{getVersionTitle(item, projectVersions[index + 1], index)}</strong>{index === 0 && <span className="version-latest">Most recent</span>}</div><small>{new Date(item.created_at).toLocaleString()}</small><ul>{describeVersionChange(item, projectVersions[index - 1]).map((change, changeIndex) => <li key={changeIndex}>{change}</li>)}</ul><small className="version-restore-note">Restoring replaces the current workspace with this snapshot.</small></div><button className="secondary-button" type="button" onClick={() => restoreProjectVersion(item.version)} disabled={restoringVersion !== null} aria-busy={restoringVersion === item.version}>{restoringVersion === item.version ? "Restoring…" : "Restore this snapshot"}</button></article>)}</div></section>}
          {saveFeedback && <p className={`feedback ${saveFeedbackType}`} role={saveFeedbackType === 'error' ? 'alert' : 'status'} aria-live={saveFeedbackType === 'error' ? 'assertive' : 'polite'}>{saveFeedback}</p>}
          <nav className="report-nav" aria-label="Jump to report section"><a href="#evidence">Evidence</a><a href="#conflict-review">Reply conflict check</a><a href="#decisions">Open decisions</a><a href="#deliverables">Deliverables</a><a href="#questions">Client questions</a><a href="#editable-brief">Editable brief</a></nav>
          <section className="source-card panel"><div className="card-title"><span className="number-tag">01</span><div><h3>Original request</h3><p>Your source of truth for this analysis</p></div></div><blockquote>{result.original_request}</blockquote></section>
          <section className="panel report-section" id="conflict-review" aria-labelledby="conflict-review-heading">
            <div className="card-title"><span className="number-tag">02</span><div><h3 id="conflict-review-heading">Check a later client reply</h3><p>Compare the client’s new message with the original request without silently changing your approved brief.</p></div></div>
            <div className="client-answer-form">
              <label className="field-label" htmlFor="conflict-client-reply">LATER CLIENT REPLY</label>
              <textarea id="conflict-client-reply" rows={4} value={conflictReply} onChange={event => setConflictReply(event.target.value)} placeholder="Paste the client’s later message here…" />
              <label className="field-label" htmlFor="conflict-review-question">OPTIONAL REVIEW QUESTION</label>
              <input id="conflict-review-question" value={conflictQuestion} onChange={event => setConflictQuestion(event.target.value)} maxLength={300} placeholder="e.g. Did the deadline or payment terms change?" />
              <button className="primary-button" type="button" onClick={reviewClientReply} disabled={conflictReviewLoading || !conflictReply.trim()} aria-busy={conflictReviewLoading}>{conflictReviewLoading ? <><span className="spinner" /> Checking reply…</> : <>Check for conflicts <span aria-hidden="true">→</span></>}</button>
              {conflictReviewError && <p className="feedback error" role="alert">{conflictReviewError}</p>}
              {conflictReport && <section className="conflict-review-result" aria-live="polite"><div className="field-label">CONFLICT REVIEW · HUMAN REVIEW REQUIRED</div><pre>{conflictReport}</pre><p className="review-note">This report is decision support, not a final verdict. Confirm any proposed revision with the client before changing the project brief.</p></section>}
            </div>
          </section>
          <section className="project-type-strip panel" aria-label="Detected project type"><span className="field-label">CHECKLIST USED</span><strong>{({ website: "Website", mobile_app: "Mobile application", general_software: "General software" })[result.project_type] || "General software"}</strong><span>Gap checks are selected for this project category.</span></section>
          <div className="summary-grid">
            <div className="summary-card"><span className="summary-icon green">✓</span><span className="summary-label">Confirmed</span><strong>{confirmed.length}</strong><small>Supported by source wording</small></div>
            <div className="summary-card"><span className="summary-icon amber">!</span><span className="summary-label">Needs clarity</span><strong>{unclear.length}</strong><small>Review before sign-off</small></div>
            <div className="summary-card"><span className="summary-icon slate">?</span><span className="summary-label">Open decisions</span><strong>{missing.length}</strong><small>Still to confirm with client</small></div>
          </div>
          {readiness && readiness.total_fields > 0 && <section className="panel readiness-panel" aria-labelledby="readiness-heading">
            <div className="readiness-heading"><div><span className="field-label">PROJECT READINESS</span><h3 id="readiness-heading">Brief completeness</h3><p>Resolved applicable checklist fields, based on the current analysis.</p><span className={`readiness-status ${readiness.status === "Blocked" ? "is-blocked" : readiness.status === "Ready for review" ? "is-ready" : "is-pending"}`}>{readiness.status || "Status unavailable"}</span></div><strong className="readiness-value">{readiness.score}%</strong></div>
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
            {questions.length === 0 ? <p className="empty-state">No follow-up questions were generated.</p> : questions.map((item, index) => <article className="question-row" key={index}><span className="question-index">{String(index + 1).padStart(2, '0')}</span><div><p>{item.question}</p><div className="question-meta"><span className={item.priority === 'high' ? 'priority high' : 'priority'}>{item.priority} priority</span><span>Linked gap: {item.linked_gap}</span></div>{item.answered ? <><p className="review-note">Client answered: {item.answer}</p>{reconciliationFeedback[index]?.type === 'success' && <p className="feedback success" role="status">Before: {reconciliationFeedback[index].before || 'TBC'} → After: {reconciliationFeedback[index].after}. Updated only “{reconciliationFeedback[index].field}” and saved version {reconciliationFeedback[index].version}.</p>}</> : <div className="client-answer-form"><label className="field-label" htmlFor={`client-answer-${index}`}>CLIENT REPLY</label><textarea id={`client-answer-${index}`} rows={2} value={clientAnswers[index] || ''} placeholder="Enter the client’s answer…" onChange={event => setClientAnswers(current => ({ ...current, [index]: event.target.value }))} /><button className="secondary-button" type="button" onClick={() => submitClientAnswer(item, index)} disabled={!clientAnswers[index]?.trim() || reconcilingAnswers[index]} aria-busy={Boolean(reconcilingAnswers[index])}>{reconcilingAnswers[index] ? "Reconciling…" : "Reconcile answer"}</button>{reconciliationFeedback[index] && <p className={`feedback ${reconciliationFeedback[index].type === 'error' ? 'error' : 'success'}`} role={reconciliationFeedback[index].type === 'error' ? 'alert' : 'status'}>{reconciliationFeedback[index].message}</p>}</div>}</div></article>)}
          </section>
          <section className="panel brief-panel" id="editable-brief"><div className="card-title"><span className="number-tag">06</span><div><h3>Your editable project brief</h3><p>Make changes here before copying or sharing.</p></div></div>
            <div className="brief-fields">{Object.entries(brief).map(([key, value]) => <label className="brief-field" key={key}><span>{key.replaceAll('_', ' ')}{briefEdits[key] && <small className="edit-provenance">User-edited · not source-verified</small>}</span><textarea rows={2} value={value || ''} placeholder="TBC — confirm with the client" onChange={event => updateBriefField(key, event.target.value)} onBlur={event => syncEditedOverview(key, event.currentTarget.value)} /></label>)}</div>
            <div className="review-confirmation"><label htmlFor="review-confirmation"><input id="review-confirmation" type="checkbox" checked={reviewConfirmed} onChange={event => setReviewConfirmed(event.target.checked)} /> <span>I have reviewed the original request, source quotes, unresolved decisions, deliverables and client questions. I understand that edits are not verified against the source.</span></label></div>
            <div className="copy-actions"><button type="button" className="primary-button" onClick={copyBrief} disabled={!reviewConfirmed}>Copy edited brief <span>↗</span></button><button type="button" className="secondary-button" onClick={copyChecklist} disabled={!reviewConfirmed}>Copy checklist</button><button type="button" className="secondary-button" onClick={copyQuestions} disabled={!reviewConfirmed}>Copy questions</button></div>
            <p className="review-note">Confirming review enables copying; it does not make AI output an agreed project specification. Obtain client agreement separately.</p>
          </section>
          <div className="report-end"><span>BRIEFLENS · PROJECT CLARITY WORKSPACE</span><button className="text-button" type="button" onClick={startNewProject}>＋ Start a new project</button></div>
        </section>
      )}
      <footer className="footer"><a className="footer-brand" href="#"><img src="/brief-lens-mark.svg" alt="" /> Brief<span>Lens</span></a><span>Clearer briefs. Better beginnings.</span><a href="#workspace">Back to workspace ↑</a></footer>
    </main>
  )
}
export default App
