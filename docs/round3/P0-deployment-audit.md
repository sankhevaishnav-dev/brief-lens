# Round 3 — P0 Vercel deployment investigation

Date: 10 December 2026

## Scope and safety

Round 3 work is isolated on `round3/stabilization`. The `main` branch and production aliases were not changed by this investigation.

## Observed deployment evidence

- Vercel project: `brief-lens` (`prj_8cq3p4vQ5AAttXcMtj3SrwivIJfI`).
- Connected Git source reported by Vercel: GitHub repository `sankhevaishnav-dev/brief-lens`.
- Failed deployment: `dpl_BPieVB1drvBAy3ChsfZEkjd8HXeU`.
- Failed deployment source: branch `fix/t07-separate-core-and-design-ambiguity`, commit `85416ee55d5f0e131527a40f45ceda65ee6f93ea6900cda1a957a72c3728a9f5`.
- Its Vercel build log reports a permanent Git clone problem before dependency installation or the Vite build.
- GitHub currently reports the repository as public and accessible; the failed source branch still exists.
- Previous successful production deployment: `dpl_FKe81ZVMLo9zqd4Za1NEQ9L9jAwB`, created from the CLI rather than the Git integration.
- A fresh preview deployment from `round3/stabilization` was then created explicitly through the existing Vercel Git connection: `dpl_DCdREJKRstgdoduBaaUgCZ6oeFCz`.
- The fresh deployment cloned the repository successfully (341 ms), installed 144 packages, ran `npm run build`, transformed 17 modules, and completed the Vite build successfully (229 ms). Vercel marked the preview deployment `READY`.
- Preview URL: https://brief-lens-11xrcri93-viper-15d8.vercel.app
- Vercel metadata confirms `VITE_API_URL` is configured for both preview and production. Its value was not decrypted or displayed during this audit.
- Render's backend remains deployed independently; this audit did not change it.

## Assessment

The application build is healthy on the Round 3 branch. The earlier clone failure was not reproducible when Vercel was asked to deploy the new branch through the same connected Git repository. Current evidence therefore points to an intermittent or source-specific Git clone failure; it does not establish a persistent repository permission problem or prove the exact underlying cause of the earlier event.

The Vite build warning about npm's unknown `cache-dir` environment setting is non-fatal and should be cleaned up separately if it originates in project-controlled configuration.

## Acceptance status

1. Round 3 preview created: PASS.
2. Git clone, dependency installation and Vite production build: PASS.
3. Preview browser journey and live API request: pending manual browser verification.
4. Production aliases unchanged: PASS (no production deployment, promotion or rollback was performed).

## Next verification

Open the preview URL, confirm the page renders, submit a safe sample request, and verify that the browser reaches the Render API. Keep production aliases unchanged until that end-to-end check passes.

No production deployment, promotion, rollback, environment-variable change, or GitHub integration change was part of this investigation.


## Round 3 increment — printable report and CLI handoff (10 Dec 2026)

- Added a **Print / Save as PDF** action to the report. It uses the browser print dialog and A4 print CSS; it is not a server-generated PDF endpoint or persistent file export.
- Frontend implementation commits: `502e0971e7bbf959f524ae6762165a78b91b93696db2aaf6e4d8f601d04ac88c` (action) and `3df9086563343698b30aeb1f4869e6483f0981ce2173a1b99167ff2a8cc841a0` (print styling).
- CLI verification and team handoff guide: `docs/round3/LOCAL-CLI-AND-VERIFICATION.md`.
- Vercel created READY preview deployments from the branch commits, including the final branch tip `69b09ff0ceb30d3eb208ab21305e4715a59defd518422cc0a76ea2dc33793895`: https://brief-lens-7vtpom9u1-viper-15d8.vercel.app
- Branch preview alias: https://brief-lens-git-round3-stabilization-viper-15d8.vercel.app
- Latest Vercel preview state observed: READY. Production remains on the previous production deployment; no promotion or production CLI command was run.
- Render service configuration confirms backend auto-deploys from `main`, root directory `backend`, with health path `/health`. Its latest recorded live deploy is commit `b76cf26bd7f32992d916b4bbd362d8a6629fa4aad9a3faf77029031e8cb46c20` (9 Dec). The Round 3 branch does not deploy backend changes to Render.
- Manual browser testing, print pagination, and live API request from the preview remain unverified and are assigned in the CLI handoff guide.
