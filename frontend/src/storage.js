export const readStoredValue = (key, fallback) => {
  try {
    const value = localStorage.getItem(key)
    return value === null ? fallback : value
  } catch {
    return fallback
  }
}

export const readStoredProjects = () => {
  try {
    const value = JSON.parse(readStoredValue('brief-lens-projects', '[]'))
    return Array.isArray(value) ? value.filter(project => project && typeof project.id === 'string') : []
  } catch {
    return []
  }
}

export const readStoredDraft = () => {
  try {
    const value = JSON.parse(readStoredValue('brief-lens-current-draft', 'null'))
    return value && typeof value === 'object' && !Array.isArray(value) ? value : {}
  } catch {
    return {}
  }
}

export const writeStoredValue = (key, value) => {
  try {
    localStorage.setItem(key, value)
    return true
  } catch {
    return false
  }
}
