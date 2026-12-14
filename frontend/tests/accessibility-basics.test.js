import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { test } from 'node:test'

const appUrl = new URL('../src/App.jsx', import.meta.url)
const cssUrl = new URL('../src/App.css', import.meta.url)
const htmlUrl = new URL('../index.html', import.meta.url)

test('workspace has a keyboard skip link and a matching landmark target', async () => {
  const app = await readFile(appUrl, 'utf8')
  assert.match(app, /<a className="skip-link" href="#workspace">Skip to workspace<\/a>/)
  assert.match(app, /<section className="workspace" id="workspace"/)
})

test('skip link becomes visible on keyboard focus', async () => {
  const css = await readFile(cssUrl, 'utf8')
  assert.match(css, /\.skip-link:focus\s*\{[^}]*transform:translateY\(0\)/)
  assert.match(css, /\.skip-link:focus\s*\{[^}]*outline:3px solid/)
})

test('interactive controls retain visible keyboard focus styling', async () => {
  const css = await readFile(cssUrl, 'utf8')
  assert.match(css, /button:focus-visible,textarea:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible/)
})

test('document declares its language and responsive viewport', async () => {
  const html = await readFile(htmlUrl, 'utf8')
  assert.match(html, /<html lang="en">/)
  assert.match(html, /name="viewport" content="width=device-width, initial-scale=1\.0"/)
})

test('reduced-motion preferences disable non-essential animation', async () => {
  const css = await readFile(cssUrl, 'utf8')
  assert.match(css, /@media\(prefers-reduced-motion:reduce\)/)
})
