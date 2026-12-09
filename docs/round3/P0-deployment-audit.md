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
