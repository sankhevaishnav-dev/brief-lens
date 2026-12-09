# Round 3 — P0 Vercel deployment investigation

Date: 10 December 2026

## Scope and safety

Round 3 work is isolated on `round3/stabilization`. The `main` branch and production aliases are not changed by this investigation.

## Observed deployment evidence

- Vercel project: `brief-lens` (`prj_8cq3p4vQ5AAttXcMtj3SrwivIJfI`).
- Connected Git source reported by Vercel: GitHub repository `sankhevaishnav-dev/brief-lens`.
- Failed deployment: `dpl_BPieVB1drvBAy3ChsfZEkjd8HXeU`.
- Failed deployment source: branch `fix/t07-separate-core-and-design-ambiguity`, commit `85416ee55d5f0e131527a40f45ceda65ee6f93ea6900cda1a957a72c3728a9f5`.
- Vercel build log: cloning the GitHub repository failed with a permanent clone problem, before dependency installation or the Vite build.
- GitHub currently reports the repository as public, accessible, and the failed source branch still exists.
- Previous successful production deployment: `dpl_FKe81ZVMLo9zqd4Za1NEQ9L9jAwB`, created from the CLI rather than the Git integration.
- Render's backend deployment is independent and remains live; this audit does not change it.

## Current assessment

The evidence does not establish an application build failure. The failed Git deployment did not reach the build stage. Because the repository and source branch are currently visible through GitHub, the exact cause of Vercel's clone failure remains unresolved. A fresh preview deployment from this isolated branch is the next diagnostic: it will distinguish a transient/source-commit-specific failure from a persistent Vercel Git integration or repository-installation problem.

## Acceptance checks

1. A preview deployment is created from `round3/stabilization`.
2. Vercel completes repository clone, dependency installation, and the Vite build.
3. The preview loads and its configured API URL reaches the Render backend.
4. Production aliases remain unchanged until the preview is verified.

No production deployment, promotion, rollback, environment-variable change, or GitHub integration change is part of this investigation.
