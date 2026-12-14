# BriefLens judge demonstration (about 3 minutes)

Use the production URL only after a fresh pre-demo smoke test. Keep the repository open in a second tab. This script uses a customer-support request that was manually exercised in production on 8 December 2026. The mobile-app regression is a short supporting example. Do not claim that these examples prove general model accuracy.

## 0:00–0:20 — Problem and product

Say:

“Freelancers and small teams often receive informal project requests that leave important decisions unresolved. BriefLens turns one pasted request into an evidence-backed draft brief. It separates what the client actually said from what still needs clarification. It does not replace the human review or client agreement.”

Open https://brief-lens-nine.vercel.app.

## 0:20–1:15 — Paste and analyse a real request

Paste this previously tested production input:

> Build a customer support ticket management system for a small company. Customers should be able to submit tickets and track their status. Staff should be able to view, assign, prioritise, and resolve tickets. Managers should receive weekly operational reports. The system should send automated email notifications whenever a ticket's status changes. SMS notifications are explicitly excluded from the initial release. We want a simple, professional interface that works on desktop and mobile. The project should be completed within six weeks. The budget, hosting provider, authentication method, expected number of users, reporting format, and detailed acceptance criteria have not yet been decided.

Run analysis. Show:
- Original request alongside the generated report.
- Confirmed requirements and their source phrases.
- SMS explicitly preserved as an exclusion, not converted into a feature.
- “Simple, professional” treated as unclear wording requiring clarification.
- Missing decisions marked TBC, plus critical blockers and linked client questions.

Say:

“Confirmed means the source contains supporting wording. Unclear or missing decisions stay open. An explicit exclusion stays out of the initial scope.”

The production run previously showed eight client questions and three critical blockers. If the fresh run differs, describe what is on screen rather than quoting those historical counts.

## 1:15–2:00 — Human review and copy

- Open the editable brief and make one small demonstration edit.
- Point out the user-edit provenance warning: [User-edited; not verified against the original request].
- Demonstrate Copy edited brief, Copy checklist and Copy questions. Paste each into a text editor if time permits.

These three copy actions and the provenance label were manually checked in production on 8 December 2026. Still verify them in the actual demo browser immediately before presenting.

Say:

“The generated brief is a draft. A user can edit and copy it, but an edit is not new evidence from the client.”

## 2:00–2:25 — Show the mobile-app regression

If time allows, run this second request:

> Build a mobile application for students to manage their study schedules, set reminders, track completed study hours, and view weekly progress reports. The app should work on Android and iOS. The target launch is in three months. The budget and authentication requirements are not yet decided.

Show that the app identifies a mobile application, does not introduce website-only fields, and leaves budget and authentication Unclear/TBC. This specific production regression was retested on 8 December 2026 after the deterministic fix. Do not generalise this one case into a claim of perfect semantic classification.

## 2:25–3:00 — Technical design, evidence and honest limits

Say:

“The frontend is React and Vite. The API is Python FastAPI with Pydantic validation. Gemini produces structured candidate analysis; backend quote checks and deterministic rules then validate and enrich it. An optional Groq fallback is implemented and was exercised locally, but production Groq configuration has not been independently verified. The frontend is deployed on Vercel and the API on Render.”

Show the repository README, docs/architecture.md and docs/testing.md.

State the latest exact-candidate CI result: **287 backend tests passed with 1 warning**; frontend tests, lint and production build passed in GitHub Actions run `49247022935` (run #524) for candidate SHA `a62840530ab8ef2d98e88502da9559de157ea2b6dd800497aa6f745c936abc53`. The backend workflow used PostgreSQL 16 and included API-level saved-project lifecycle and client-reply reconciliation integration tests. The run generated and uploaded the scope-conflict, payment-conflict and SCV3 evaluation artifacts. The latest recorded SCV3 evaluation remains scoped to 38 candidate cases: 12 evaluated (4 scope-positive candidates and 8 negative controls), 26 unsupported; its diagnostic 100% figures apply only to those 12 cases and are not a broad accuracy claim. Also state that the mobile-app regression and selected edit/copy workflows were manually retested in production on 8 December 2026; they are bounded developer-reported observations, not independent audits or user research. Do not claim a measured semantic-accuracy percentage.

Close:

“BriefLens helps make uncertainty visible before work begins. The final brief still needs human review and client confirmation.”

## Pre-demo checklist

- [ ] Open the deployed frontend and confirm a fresh analysis succeeds.
- [ ] Use a clean browser profile with no unrelated saved workspace.
- [ ] Confirm backend availability; do not expose environment files or credentials.
- [ ] Recheck edit provenance and all three copy actions in the demo browser.
- [ ] Keep the exact tested customer-support and mobile-app inputs ready.
- [ ] Keep the repository, README, architecture and testing records open.
- [ ] Have a short screen recording or genuine screenshots as a backup, if captured from the tested build.
- [ ] Disclose Gemini, optional Groq fallback, Vercel, Render, React, Vite, FastAPI, Pydantic and relevant dependencies.
- [ ] Do not claim user research, WCAG conformance, accuracy percentages or production Groq failover without evidence.
