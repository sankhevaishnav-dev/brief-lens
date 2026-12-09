# Round 3 — Local CLI verification and handoff

Date: 10 December 2026
Branch: `round3/stabilization`

## Changes made in this branch

- Added a **Print / Save as PDF** action to the reviewed report.
- Added A4 print styling so the browser print dialog focuses on the report rather than the workspace chrome.
- This is a browser print-to-PDF workflow. It is not a server-generated PDF endpoint and it does not provide cloud storage.
- Existing saved projects remain in browser `localStorage`; they are not server-side persistent.

## Evidence and deployment safety

- The branch is isolated from `main`.
- No production alias, production environment variable, Render service, or database was changed.
- Vercel preview builds are being used to validate the branch.
- A READY build proves compilation and deployment only. It does not prove browser rendering, PDF pagination, or frontend-to-Render API connectivity.

## Run the actual local Vercel CLI workflow

Run these commands in PowerShell from the repository's `frontend` directory. Keep the existing local `.vercel` project link; do not delete it.

```powershell
cd path\to\brief-lens\frontend
vercel whoami
vercel project ls
vercel pull --yes --environment=preview
npm ci
npm run lint
npm run build
vercel
```

- `vercel whoami` confirms the CLI is authenticated as the intended account.
- `vercel project ls` confirms the project is visible to that account.
- `vercel pull` syncs the Preview project configuration and environment variables into local Vercel files. Do not share or commit generated `.vercel` files.
- `npm ci`, lint and build verify the local frontend before deployment.
- `vercel` creates a Preview deployment. Use the URL printed by the CLI for the manual checks below.

If the local project is not linked, stop and run `vercel link` interactively from `frontend`, selecting the existing team and **brief-lens** project. Do not create a second project.

## Preview acceptance test

1. Open the Preview URL in a private/incognito browser window.
2. Confirm the page renders without a blank screen or visible layout breakage.
3. Paste: `Build a 5-page portfolio website with a gallery and contact form. Launch by 20 December 2026.`
4. Run analysis. Confirm a report appears and the original request remains visible.
5. Confirm requirements, source quotes, missing fields, blockers, deliverables and client questions render.
6. Edit one brief field, tick a deliverable, and confirm review. Verify the three copy actions still work.
7. Click **Print / Save as PDF**. In the browser print dialog, choose **Save as PDF**. Check A4 page breaks, all report sections, readable text, and no clipped content. Cancel if the layout is broken and report the issue.
8. Open DevTools → Network. Confirm the `POST /api/briefs/analyze` request reaches the Render API and returns a successful response. If it fails, record the status and browser console error; do not paste secrets.
9. Save a project, refresh the same browser, and reopen it. This tests browser-local storage only, not server persistence.
10. Repeat once with a clearly non-project input and once with a short/empty input. Confirm useful validation messages and that the previous report is not silently lost.

## Production release — do not run until Preview passes

Only after the preview acceptance test succeeds and the team approves release:

```powershell
vercel pull --yes --environment=production
npm run lint
npm run build
vercel --prod
```

After the CLI reports the production URL, open the canonical production domain and repeat the smoke test. Do not use `--force`, `--prebuilt`, `vercel promote`, or `vercel rollback` as a troubleshooting shortcut.

## Tasks that still require team-side access or approval

### A. Confirm the real CLI setup
1. Run `vercel whoami` from `frontend`.
2. Run `vercel project ls`.
3. Confirm the selected project is `brief-lens` under the intended team.
4. Share only the command output with tokens, environment values and local paths redacted.

### B. Browser and end-to-end checks
1. Complete the Preview acceptance test above.
2. Send the preview URL, whether analysis succeeded, and any HTTP status/console error.
3. Do not send API keys, `.env` files, or screenshots that expose secrets.

### C. Server-side saved briefs and durable PDF files
The Round 2 report explicitly did not claim server-side save/export as working. The repository's current frontend saves projects to `localStorage`, which is tied to one browser profile. No persistence database contract has been verified in this audit. A real cross-device save/reopen feature requires selecting/approving a database and defining ownership/authentication, retention and deletion rules. Do not call localStorage cloud persistence.

### D. Client-answer reconciliation and version history
No production-ready answer → linked-gap reconciliation → before/after diff → version snapshot → restore flow was verified in the deployed source reviewed here. This needs a defined data model and integration tests before it can be claimed complete.

### E. Production release approval
The production domain is live on the existing deployment. The Round 3 branch must pass the preview checks first. A team member with local CLI access must run the production commands only after approval and capture the resulting deployment URL and commit SHA.

## Known limitations of this increment

- Print-to-PDF relies on the user's browser print dialog; the user must choose Save as PDF.
- Print pagination needs visual verification in Chrome/Edge and at least one mobile-sized viewport.
- It does not create a server-side PDF, persist files, or synchronize saved briefs between devices.
- Conflict detection and gap/quote metrics still require the frozen labelled dataset and a fresh measured run.
