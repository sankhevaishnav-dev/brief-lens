# Round 3 automation status and remaining acceptance work — 14 December 2026

## Purpose and evidence boundary

This record captures repository-verifiable work and external acceptance gates. It does not claim human reviews, user research, member approvals, WCAG conformance, or successful Agentverse delivery where no such evidence exists.

## Automation completed / source-verified

| Workstream | Repository evidence | What this establishes | What it does not establish |
|---|---|---|---|
| Saved project lifecycle (BL-03) | PostgreSQL-backed API integration tests and prior CI records in the E01–E18 register | Automated API coverage for create/read/edit/history/restore/PDF paths | Fresh authenticated browser journey on the release deployment |
| Client reply/history (BL-04) | PostgreSQL-backed reconciliation tests and closed-gap protection | Automated API coverage for reply reconciliation and history | Real client approval or browser E2E |
| Reliability (BL-07) | Request validation, provider retry/fallback, malformed JSON, timeout, DB/PDF error and token-isolation tests listed in the evidence register | Mocked/unit/API failure-path coverage | Real provider quota, browser network interruption, live DB outage/recovery |
| SCV3 (BL-05) | 38-case CSV; documented runner result supports 12 cases and reports 26 unsupported | Scope-limited diagnostic coverage with explicit unsupported cases | Full 38-case performance or independent correctness |
| Quality metrics (BL-06) | quality_metrics.py and evaluate_adjudicated_quality.py | Literal quote presence and deterministic gap overlap are distinct from adjudicated semantic quote support and gap coverage | Final semantic quality rates; reviewer templates remain unadjudicated |
| Accessibility source review (BL-09) | Responsive CSS, native controls, focus styles, live regions and skip navigation described in source audit | Implementation-level accessibility affordances | Keyboard, screen-reader, contrast, zoom and mobile acceptance |
| Documentation (BL-10/11) | README, architecture, API, data lifecycle, testing, evidence register, demo and completion guide | Documentation and known limitations are recorded | Evidence completeness for human-only gates |

## Metric integrity checks

1. Literal quote presence is not semantic support. A quote can occur in the request and still fail to support the extracted requirement.
2. Gap coverage must use only independently adjudicated applicable missing fields. Provisional expected fields must not be used as a final denominator.
3. Missing analyses are recorded as failures/misses, not successful empty outputs.
4. Unsupported SCV3 cases are not passes and must remain visible in every aggregate.
5. A zero denominator must be reported as N/A, not 100%.
6. Case-level false-positive rate and field-level precision/recall answer different questions; do not substitute one for the other.

## Agentverse bridge status

The isolated bridge is not accepted as operational. Build success is not deploy success. Render showed a new process start followed shortly by uAgent shutdown messages; no completed deployment event or real Agentverse request/response was evidenced. The previous instance's agent.run() shutdown traceback is separate from the latest run_async() code. Keep this integration isolated and do not describe it as a working product feature until deployment completion, proxy registration and a signed end-to-end message exchange are observed.

## Human-only acceptance gates

These require real people or physical interaction and must not be fabricated by automation:

- Two independent SCV3 reviewers complete all 38 case decisions, followed by adjudication of disagreements.
- Independent reviewers adjudicate semantic quote support and applicable missing-field expectations for BL-06.
- A person performs keyboard-only, screen-reader, contrast, 200% zoom/reflow and mobile touch walkthroughs on the release candidate.
- Consenting representative users complete the documented usability task; record anonymous observations and limitations.
- Each team member confirms their own actual Round 3 contribution and approves the wording.
- The team rehearses the final demo and captures authentic evidence from the exact release candidate.

## Release gates

Do not claim 100/100 or production readiness until all applicable gates are evidenced. Do not merge the integration PR or alter production deployment without explicit approval. Preserve raw outputs, commit SHA, environment, timestamps and denominator definitions for each measured result.