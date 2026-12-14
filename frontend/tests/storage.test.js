import assert from 'node:assert/strict'
import { afterEach, test } from 'node:test'
import { readStoredDraft, readStoredProjects, readStoredValue, writeStoredValue } from '../src/storage.js'

const originalStorage = globalThis.localStorage

afterEach(() => {
  if (originalStorage === undefined) delete globalThis.localStorage
  else globalThis.localStorage = originalStorage
})

const installStorage = (entries = {}, overrides = {}) => {
  globalThis.localStorage = {
    getItem: key => Object.hasOwn(entries, key) ? entries[key] : null,
    setItem: (key, value) => { entries[key] = String(value) },
    ...overrides,
  }
  return entries
}

test('readStoredValue returns stored text and uses fallback for absent keys', () => {
  installStorage({ present: 'saved' })
  assert.equal(readStoredValue('present', 'fallback'), 'saved')
  assert.equal(readStoredValue('missing', 'fallback'), 'fallback')
})

test('readStoredValue fails safely when browser storage is unavailable', () => {
  delete globalThis.localStorage
  assert.equal(readStoredValue('draft', 'fallback'), 'fallback')
})

test('readStoredProjects keeps only records with string IDs', () => {
  installStorage({ 'brief-lens-projects': JSON.stringify([{ id: 'p1' }, { id: 2 }, null, {}]) })
  assert.deepEqual(readStoredProjects(), [{ id: 'p1' }])
})

test('readStoredProjects recovers from malformed or wrong-shaped JSON', () => {
  installStorage({ 'brief-lens-projects': '{broken' })
  assert.deepEqual(readStoredProjects(), [])
  installStorage({ 'brief-lens-projects': JSON.stringify({ id: 'not-an-array' }) })
  assert.deepEqual(readStoredProjects(), [])
})

test('readStoredDraft accepts an object and rejects malformed or non-object values', () => {
  installStorage({ 'brief-lens-current-draft': JSON.stringify({ request: 'saved request' }) })
  assert.deepEqual(readStoredDraft(), { request: 'saved request' })
  installStorage({ 'brief-lens-current-draft': '[]' })
  assert.deepEqual(readStoredDraft(), {})
  installStorage({ 'brief-lens-current-draft': '{broken' })
  assert.deepEqual(readStoredDraft(), {})
})

test('writeStoredValue reports success and storage failures accurately', () => {
  const entries = installStorage()
  assert.equal(writeStoredValue('draft', 'value'), true)
  assert.equal(entries.draft, 'value')
  installStorage({}, { setItem: () => { throw new Error('quota exceeded') } })
  assert.equal(writeStoredValue('draft', 'value'), false)
})
