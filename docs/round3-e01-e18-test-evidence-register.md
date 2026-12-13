# Round 3 E01–E18 test evidence register

This register separates observed evidence from untested acceptance criteria. A feature being implemented, a CI unit test passing, or a historical/manual report is not by itself an end-to-end pass.

| ID | Roadmap scenario | Current evidence/status | Evidence still required |
|---|---|---|---|
| E01 | Valid clear request | Raw T01, T04, T06 and T08 model outputs supplied; raw output alone is not an inspected pass. | Inspect current candidate UI output and verify source quotes and structured fields. |
| E02 | Vague request | Raw T02, T03, T07 and T09 outputs supplied; not independently graded. | Compare expected vs actual ambiguity handling and confirm no invented certainty. |
| E03 | Empty / whitespace | Not verified in current candidate. | Confirm validation, no provider call, and no crash. |
| E04 | Malformed / unrelated input | T10 unrelated input was rejected by the shared project-term check; this is one observed rejection, not full malformed-input coverage. | Test malformed JSON-like input and unrelated prompts; inspect response and logs. |
| E05 | Very long input | Not verified. | Test boundary-length and over-limit input; confirm bounded response and responsive UI. |
| E06 | Repeated submit | Not verified. | Repeat submission and inspect duplicate records, request state and race behavior. |
| E07 | Project type regression | Not verified on current candidate. | Test website, mobile app and general software; check category-specific fields. |
| E08 | Exact/partial/altered/negated quote | Provisional T01–T09 quote review added; T02 and T06 partial spans and T08 broad spans flagged. Not independent adjudication. | Test exact, partial, altered and negated examples; separately record literal substring and semantic support. |
| E09 | Edit then copy | Not verified on current candidate. | Compare copied brief, checklist and questions against latest user edits. |
| E10 | Refresh/reopen | User previously reported production save/refresh/reopen persistence working. This is manual report, not an attached test artifact. | Retain dated clean-session evidence against the exact release candidate. |
| E11 | Network interruption | Not verified. | Interrupt network during save/analyse; verify recoverable error and preserved input. |
| E12 | Provider timeout/quota | Not verified against current deployed provider configuration. | Trigger or safely simulate timeout/quota; record fallback or service-unavailable behavior. |
| E13 | Malformed provider JSON | Not verified. | Exercise schema validation with malformed provider response; ensure no unsafe partial output. |
| E14 | Database unavailable | Not verified. | Test controlled DB outage; verify no false save success and redacted logs. |
| E15 | Concurrent stale update | PR #40 head `80b195f0` adds route-level stale PATCH/restore protection and a restore race regression; CI run `49078740414` passed backend tests. Production two-session test is not done. | Test two browser sessions against same project; confirm stale save receives conflict and latest data remains intact. |
| E16 | PDF export failure | User previously reported production PDF reflects latest saved state. Failure-path behavior not verified. | Force export failure and verify clear error, saved project remains available, no false success. |
| E17 | Authentication failure | PR #40 adds cross-project token-isolation coverage across read, update, reconcile, versions, restore, export and delete; CI run `49078740414` passed. This is automated route evidence, not a live production test. | Test unauthorized project access and cross-project isolation on the release candidate. |
| E18 | Mobile + keyboard | Not verified on current candidate. | Test 390×844, keyboard-only core journey, visible focus, Enter/Space, no trap and 200% zoom. |

## Raw T01–T10 run provenance

- Run timestamp: 2026-12-12T06:26:45.509851+00:00
- Model: gemini-3.8-flash
- Cases: 10; completed: 9; expected rejection: 1; errors: 0
- T10 was rejected by the same project-term check used by POST /api/briefs/analyze.
- Raw model output is not a labelled pass/fail result. T01–T10 provisional annotations are in:
  - `docs/round3-bl06-gap-adjudication-t01-t10-provisional.csv`
  - `docs/round3-bl06-quote-adjudication-t01-t10-provisional.csv`
- Expected-gap annotations are provisional and prompt-derived. Do not calculate or publish gap coverage until independent reviewers freeze the expected applicable-gap denominator.
- Quote review is provisional. Model `quote_found` status is not semantic validation.

## CI evidence for current documentation/evaluation candidate

- Workflow run: 49077679621
- Branch: `evaluation/scv3-labelled-benchmark`
- Head commit: `870803d504f2cd25c00e093bf319052f28724e21f17f9725137a17abab237e56`
- Frontend lint and build: passed.
- Backend tests: passed.
- Scope-conflict, payment-conflict and SCV3 evidence generation/upload: passed.
- SCV3 artifact: `scv3-candidate-evaluation-382ded70785508bb4d9cc0b8415c1dfdc5f6b1e7b962834e794c99bf86c94dbd` (artifact ID `16661410052`).
- Separate reliability CI on PR #40 head `80b195f0fd62718e17061576e60ffd3a5d845bfd6292129ce61a42166e7f67ab`: run `49078740414`; backend tests, frontend lint and build passed. This is not a run on the SCV3 documentation branch or a production deployment.
- CI success does not imply E01–E18 end-to-end acceptance.

## Release gate status

- G4 remains open: independently labelled SCV3 and valid gap/quote denominators are outstanding.
- G5 remains open: E03–E07 and E11–E14 require current evidence; E15/E16 have only partial coverage.
- G6 remains open: mobile, keyboard, zoom and first-use usability evidence required.
- G7 remains open: final clean-clone/setup, privacy/security disclosures and accurate final submission documentation still need release-candidate review.
- G8 remains open: final URL, PDF, contribution confirmations and organiser submission-integrity checks must be verified.

Do not mark any row PASS until the stated evidence is captured against the exact release candidate.