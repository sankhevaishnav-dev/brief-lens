# Round 2 current status — 9 December 2026

This is a working status snapshot for the `ui/round2-workspace-refinement` branch. It separates developer-reported local verification, repository work, hosting observations and tasks requiring a live test or team decision. It is not a claim that Round 2 submission is complete.

## Verified local test results (developer-reported)

- Focused mobile-app gap regression suite: **4 passed**.
- Full backend test suite: **178 passed, 1 warning** (`python -m pytest -q`, from `backend`).
- The warning is a third-party deprecation warning: FastAPI telemetry imports `opentelemetry._logs`, deprecated since OpenTelemetry 1.46.0.
- Earlier provider/schema and Groq fallback diagnostics were reported passing locally. This does not verify production Groq failover.
- These are developer-reported local results, not independent CI or production verification.

## Repository documentation work completed

- Updated README and testing records with the latest local test count.
- Updated demo script and issue log to use the latest test count.
- Clarified that the reviewed T02/T04/T07/T08/T10 subset is not a complete T01–T10 evaluation.
- Added this current-status record and retained historical test snapshots rather than rewriting them.
- Reviewed current evaluation, testing, bug-log and demo documentation for outstanding evidence tasks.

## Hosting audit — checked 9 December 2026

- **Vercel production:** project `brief-lens` has a READY production deployment on `ui/round2-workspace-refinement`, commit `bb052dcc88f5544500c163d9b47157c2eb24c818153ca9a23ab4a99e65cfa13c` (message: “Remove Round 2 label from workspace”). The production alias is `https://brief-lens-nine.vercel.app`. This commit predates the latest feature-branch work and documentation commits, so it does not prove the current branch head is deployed.
- **Vercel preview:** the latest inspected preview attempts for the branch failed with **“Cloning failed”**. A previous CLI attempt was separately rejected by the team's 100-deployments-per-day quota. These are distinct deployment blockers; do not describe the latest branch as successfully preview-deployed.
- **Render backend:** service `brief-lens-api` is live at `https://brief-lens-api.onrender.com`, with auto-deploy enabled for branch `main` (root directory `backend`). Its latest listed live deploy is commit `e6c3add5de8ddd6f1341097899318533f78c9cf28274b20e1e31266e088e1b37` (“Correct mobile feature regex word boundaries”), not the latest feature-branch head. The newest role-permission fix and subsequent documentation commits are therefore not established as deployed on Render.
- A successful hosting status is not a fresh end-to-end browser test. No new production analysis, console/network trace, CORS check or screenshots were captured as part of this audit.
- Do not change Render's production branch or merge to `main` without the team's explicit deployment decision. Do not claim the latest mobile role-permission fix is live until deployed and retested.

## Remaining checklist

### Evidence and evaluation
- [ ] Run and manually label the complete T01–T10 evaluation using the real configured AI provider; preserve raw outputs.
- [ ] Calculate quote-verification rate and gap-coverage rate from item-level annotations; include numerators, denominators and sample size.
- [ ] Record editable-output rate and per-case processing-time median only after reviewing all applicable runs.
- [ ] Retest previously partial cases T04 and T07 after the relevant fixes; preserve old results separately.
- [ ] Complete supplementary edge-case checks (empty/long input, repeated requirements, conflicting dates, quote matching, malformed model output, provider outage, edit synchronisation and copy actions).

### Deployment and production verification
- [ ] Resolve the Vercel Git-clone failure with the project/team owner and deploy the intended latest frontend commit.
- [ ] Team decides how to deploy the feature branch safely to Render (change configured branch or merge through the agreed workflow).
- [ ] After deployment, run fresh production tests for mobile-app features and role permissions, contradictory email-notification scope, general task-management web application routing, and existing website scenarios.
- [ ] Verify edit/copy actions in a fresh browser session and capture genuine screenshots or a short recording.
- [ ] Capture production API/network, CORS and console evidence.
- [ ] Confirm production Groq credentials are populated and test live fallback only if the team intends to rely on it.

### Usability, accessibility and submission
- [ ] Complete contrast checks and, if feasible, a screen-reader review; do not claim WCAG conformance without an appropriate audit.
- [ ] Confirm each member's actual contribution with the team and finalise the contribution statement.
- [ ] Perform a fresh pre-demo smoke test on the exact deployed build and update the demo evidence.

## Next local verification command

From the repository root in PowerShell:

```powershell
git pull --ff-only origin ui/round2-workspace-refinement
cd backend
$env:PYTHONPATH = (Get-Location).Path
python -m pytest -q
```

Do not expose API keys, environment variable values or private user data in evidence. Do not report a metric, deployment, user test or contribution as complete without its supporting record.
