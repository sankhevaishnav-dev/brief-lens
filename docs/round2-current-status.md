# Round 2 current status — 9 December 2026

This is a working status snapshot for the `ui/round2-workspace-refinement` branch. It separates developer-reported local verification, repository changes, hosting observations and work that still requires team action. It is not a claim that Round 2 submission is complete.

## Verified locally by the project developer

- Focused mobile-app gap regression suite: **4 passed**.
- Full backend test suite: **178 passed, 1 warning** (`python -m pytest -q`, from `backend`).
- The warning is a third-party deprecation warning: FastAPI telemetry imports `opentelemetry._logs`, deprecated since OpenTelemetry 1.46.0.
- Earlier provider/schema diagnostic and Groq fallback diagnostic were reported passing. The Groq live fallback check was local, not production.
- These are developer-reported local results; no independent CI run was returned for the latest commits.

## Repository work completed in this update

- Updated root README test count and warning description.
- Updated `docs/testing.md` with the latest 178-test and 4-focused-test results.
- Updated the demo script and issue log to use the latest test count.
- Clarified in `docs/evaluation-set.md` that the available reviewed subset is not sufficient evidence for a complete T01–T10 evaluation.
- Preserved historical test records rather than silently rewriting older snapshots.

## Hosting / deployment observations

- Render service `brief-lens-api` is configured to deploy from branch `main`, not `ui/round2-workspace-refinement`. The latest listed live backend deploy is an earlier commit, so the latest feature-branch mobile gap fixes are not established as deployed on Render.
- GitHub commit status for the documentation update reported Vercel build-rate-limit failures. No successful new deployment of these latest commits was verified.
- Do not claim the newest mobile-app fix is live in production until the backend branch is deployed and the mobile regression is retested against the production URL.

## Remaining work requiring the project team or a live test environment

1. Pull the latest feature branch and rerun the full backend suite locally after the documentation commits (documentation-only changes should not affect runtime code, but record the final result).
2. Resolve the Vercel build-rate limit with the team owner or wait until the quota resets; then deploy the latest frontend branch if needed.
3. Decide and safely deploy the verified backend changes to Render. Its current configured branch is `main`; changing deployment branch or merging requires the team's deployment decision.
4. Run the complete T01–T10 labelled evaluation using the real configured AI provider, preserve raw outputs, and record Pass/Partial/Fail per criterion. Calculate quote-verification and gap-coverage metrics from item-level annotations.
5. Retest the mobile fitness-app scenario, explicit role permissions, and previously identified contradiction/web-app scenarios against the deployed production build.
6. Verify deployed edit/copy actions in a fresh browser session and capture genuine screenshots or a screen recording.
7. Complete production network/console/CORS checks and accessibility evidence (including contrast and, if feasible, screen-reader review).
8. Confirm production Groq credentials and test production fallback only if the team intends to rely on it.
9. Confirm each member's actual contribution with the team and finalise the submission statement.

## Commands for the next local verification

From the repository root in PowerShell:

```powershell
git pull --ff-only origin ui/round2-workspace-refinement
cd backend
$env:PYTHONPATH = (Get-Location).Path
python -m pytest -q
```

Do not expose API keys, environment variable values, or private user data in evidence. Do not report a metric, deployment, user test, or contribution as complete without its supporting record.
