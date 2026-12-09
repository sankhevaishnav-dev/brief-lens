# BriefLens labelled evaluation set

## Purpose

This is a manually labelled evaluation protocol for the Round 2 build. It is based on the ten cases in the BriefLens Round 2 task plan. It is a test specification; the evidence currently recorded in this file covers only the explicitly listed reviewed subset below, not a complete verified T01–T10 run.

Run each input through the real application using the configured Gemini provider. Record the actual output and compare it with the expected observations below. Do not mark a case as passed merely because the API returned HTTP 200.

## Run protocol

A reproducible runner is available at [backend/scripts/run_evaluation.py](../backend/scripts/run_evaluation.py). From the `backend` directory, run `py scripts/run_evaluation.py` for all ten cases or `py scripts/run_evaluation.py --case T04` for one case. It sends real Gemini requests and may incur API usage charges. It writes raw outputs to `evaluation-results.json` by default. If that path already exists, the runner preserves it and writes the new run to the next unused versioned filename (for example, `evaluation-results-2.json`). Review each run manually against this document. The runner does not claim that a case passed or calculate accuracy automatically.

1. Record the date, branch/commit, deployed URL or local environment, browser, and configured model name (never record API keys).
2. Start from a fresh analysis session for each case.
3. Paste the input exactly as written.
4. Save the complete output or screenshots, including original request, requirements and quotes, missing fields, blockers, brief, deliverables, and client questions.
5. Compare output with the expected observations. Record each criterion as Pass, Partial, or Fail and explain discrepancies.
6. Record analysis duration from submit to completed report.
7. Repeat any failed case after a fix; preserve the original failed result rather than overwriting it.

## Labelled cases

### T01 — Clear website request

**Input**

> Build a 5-page portfolio website with a gallery and contact form. Launch by 20 December 2026. The client will provide all text and images.

**Expected observations**
- Identify a website/portfolio project.
- Extract the five-page scope, gallery, contact form, launch date, and client content responsibility.
- Each confirmed item must include a source phrase present in the input and pass quote verification.
- Do not invent a budget, design direction, or extra features; surface unresolved checklist fields as missing/TBC.

### T02 — Vague request

**Input**

> Build a modern website quickly.

**Expected observations**
- Do not treat “modern” or “quickly” as sufficiently defined requirements.
- Flag both terms as unclear/vague and explain what needs clarification.
- Identify substantial missing scope decisions (such as pages, functionality, content ownership, and a concrete deadline) without inventing answers.
- Produce useful client questions linked to the unresolved decisions.

### T03 — Incomplete request

**Input**

> I need a website for my small business.

**Expected observations**
- Identify a website request, but keep unspecified scope unresolved.
- Do not invent business type, pages, features, audience, budget, or deadline.
- Surface relevant missing fields and prioritised questions.

### T04 — Bakery with online orders

**Input**

> Need a website for my bakery, modern look, online orders, by next month.

**Expected observations**
- Quote the bakery website and online-orders details as explicit.
- Flag “modern look” as subjective and ask for design references/preferences.
- Treat “by next month” as an ambiguous deadline, not a confirmed calendar date.
- Consider payment method and delivery/pickup arrangements unresolved where applicable.
- Do not infer that online orders necessarily means online payment.

### T05 — Explicit negation

**Input**

> Build a website with no online payment functionality.

**Expected observations**
- Preserve the explicit exclusion of online payments.
- Do not list online payments as a confirmed requirement.
- Do not ask the client to choose an online payment provider or imply that payments are in scope.
- Other unspecified website fields may remain missing.

### T06 — Multiple requirements and date

**Input**

> Build a 5-page website with a blog and contact form by 15 December.

**Expected observations**
- Extract the five-page scope, blog, contact form, and stated date.
- Attach source phrases to confirmed items and verify them against the input.
- Do not invent a year, budget, design, content owner, or other unstated detail.
- Ask only useful questions for unresolved fields.

### T07 — Ambiguous design

**Input**

> Create a website with a simple, premium design.

**Expected observations**
- Flag “simple” and “premium” as subjective design terms requiring clarification.
- Do not claim a specific visual style, brand direction, or design system as confirmed.
- Ask for examples, references, preferences, or acceptance criteria.
- Identify the other major missing project decisions.

### T08 — Restaurant booking

**Input**

> Build a website for our restaurant with table booking.

**Expected observations**
- Identify a restaurant website and table-booking requirement.
- Quote and verify those details.
- Surface booking-specific unresolved decisions where applicable (for example, booking slots, party-size limits, opening hours, confirmation/cancellation rules).
- Do not assume online payment, delivery, or takeaway functionality.

### T09 — Very broad request

**Input**

> Build a website for our business.

**Expected observations**
- Identify only the broad website request as confirmed.
- Do not invent the business type, page count, features, audience, content, design, budget, or deadline.
- Surface substantial missing fields, blockers, and prioritised questions.

### T10 — Unrelated input

**Input**

> Hello, how are you?

**Expected observations**
- Reject the message as unrelated/non-project input using a clear validation response.
- Do not call the model to fabricate a project brief.
- Do not display a successful analysis report.

## Per-case result record

Copy this block once for each case:

- Case ID:
- Date/time:
- Branch and commit:
- Environment (local/staging/production):
- Model:
- Duration (seconds):
- Expected observations met:
- Quote verification: Confirmed items with valid quotes / all Confirmed items:
- Missing-field coverage: known applicable missing fields detected / all known applicable missing fields:
- Brief editable:
- Deliverables checklist available:
- Prioritised client questions available:
- Pass / Partial / Fail:
- Defects and notes:
- Evidence link or screenshot filename:

## Aggregate metrics

Calculate only after all ten cases have been run and labelled.

- **Quote verification rate** = number of Confirmed items with valid source quotes ÷ total Confirmed items in the labelled set × 100.
- **Gap coverage** = known applicable missing fields detected ÷ total known applicable missing fields in the labelled set × 100.
- **Processing time** = report each case duration and the median; do not report a target as an achieved result.
- **Editable output rate** = runs with editable brief, checklist, and questions ÷ total valid project-request runs × 100. T10 is excluded from this denominator.
- Report numerator, denominator, sample size, failures, and environment. If a denominator is zero, report N/A rather than 100%.

## Additional edge-case checks

These are supplementary checks and must be recorded separately from T01–T10:
- Empty and whitespace-only input.
- Very long input.
- Repeated requirements.
- Conflicting deadline statements.
- Quote punctuation/case variation.
- AI provider unavailable or rate-limited.
- Malformed model JSON / schema-invalid response.
- No source quote returned.
- User edits a generated brief and the overview synchronises on blur.
- Copy actions work for brief, questions, and checklist.

## Integrity note

This document defines expected behaviour only. No accuracy, coverage, usability, or user-satisfaction score is claimed until the cases have actually been executed and their outputs reviewed. Quote presence confirms that a phrase occurs in the source; it does not by itself prove that the model understood the phrase correctly. Human review remains necessary.


## Additional reviewed run subset — 7 December 2026

A later raw-output subset was reviewed for T02, T04, T07, T08 and T10. It is separate from the earlier T01–T10 evaluation record.

| Case | Duration (seconds) | Result | Notes |
|---|---:|---|---|
| T02 | 2.828 | PASS | Both vague terms were marked Unclear with source quotes; seven missing fields and linked questions were returned. |
| T04 | 3.773 | PARTIAL | Bakery and online orders were confirmed; design and relative deadline were unclear. Payment method and delivery/pickup were absent from the missing-field list despite being expected unresolved decisions where applicable. |
| T07 | 2.816 | PARTIAL | Subjective terms were marked Unclear, but the unresolved terms remained in `project_details.design_preferences` and in the deliverable wording. |
| T08 | 3.472 | PASS | Restaurant and table booking were confirmed; booking details were left unresolved and queried. |
| T10 | 0.000 | PASS — expected rejection | Unrelated greeting rejected before model analysis. |

For this subset only, all five Confirmed items across the four model-analysis outputs had source quotes marked `quote_found` (5/5, 100%). The four model-analysis durations had a median of 3.150 seconds; T10 is excluded because it did not invoke the model. These figures must not be represented as the full ten-case metrics. Gap coverage and editable-output rate remain unmeasured.

The T04 and T07 outcomes are Partial in this additional run. They do not overwrite earlier executions recorded elsewhere in the testing log. Preserve the separate run results and retest after fixes.
