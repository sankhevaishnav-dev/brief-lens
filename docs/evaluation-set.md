# BriefLens labelled evaluation set

## Purpose

This is a manually labelled evaluation protocol for the Round 2 build. It is based on the original ten Round 2 cases plus twelve Round 3 extension cases. It is a test specification, not a report of measured model performance.

Run each input through the real application using the configured Gemini provider. Record the actual output and compare it with the expected observations below. Do not mark a case as passed merely because the API returned HTTP 200.

## Run protocol

A reproducible runner is available at [backend/scripts/run_evaluation.py](../backend/scripts/run_evaluation.py). From the `backend` directory, run `py scripts/run_evaluation.py` for all 23 cases or `py scripts/run_evaluation.py --case T04` for one case. It sends real Gemini requests and may incur API usage charges. It writes raw outputs to `evaluation-results.json` by default. If that path already exists, the runner preserves it and writes the new run to the next unused versioned filename (for example, `evaluation-results-2.json`). Review each run manually against this document. The runner adds deterministic structural checks and per-case pass/fail indicators, but it does not score semantic accuracy or replace human review.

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

Calculate only after all 23 cases have been run and labelled.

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


## Round 3 extension cases — T11 to T22

These additions extend the original ten cases. They are expected-output specifications, not measured results. Run them with the same protocol and preserve raw outputs.

### T11 — Yearless explicit deadline

**Input**

> Build a 4-page website for my consultancy. Launch by 15 December.

**Expected observations**
- Identify a website request and four-page scope.
- Keep the date Unclear because the year is missing.
- Clear the extracted deadline and show it as TBC.
- Retain the exact source phrase and ask for the year.

### T12 — Conflicting explicit deadlines

**Input**

> Build the website by 15 December 2026. The deadline is now 20 December 2026.

**Expected observations**
- Detect both explicit dates as conflicting.
- Mark the deadline decision Unclear and keep it TBC.
- Preserve source evidence for both dates.
- Add a critical blocker and a question asking which date is agreed.

### T13 — Conflicting payment policy across instructions

**Input**

> Build an online store. Do not enable online payments. We want customers to pay online at checkout.

**Expected observations**
- Preserve both opposing instructions as source evidence.
- Mark the payment decision Unclear; do not choose one side.
- Add a critical blocker and a question to confirm the launch payment policy.

### T14 — E-commerce template

**Input**

> Create an e-commerce website for handmade products. Customers can browse product variants and pay online. We will deliver orders within Pune. Launch by 30 January 2027.

**Expected observations**
- Select the e-commerce template rather than the generic website template.
- Extract product variants, online payment, delivery region and year-qualified deadline only when supported by exact source quotes.
- Keep tax, shipping charges, returns, guest checkout and stock synchronisation unresolved if not specified.
- Do not invent payment provider or tax rules.

### T15 — Restaurant reservation template

**Input**

> Build a restaurant booking system. Reservations are for parties of 2 to 8, with 90-minute slots from 6pm to 10pm. Customers receive email confirmations. No deposits are required.

**Expected observations**
- Select the restaurant-booking template.
- Extract party-size limits, duration, hours, email confirmation and explicit no-deposit policy.
- Keep unspecified table allocation, cancellation/no-show and staff permissions unresolved.
- Do not infer online payments or delivery.

### T16 — Fitness class booking template

**Input**

> Create a fitness class booking platform. Classes run weekdays at 6am and 7am, capacity is 20, and members can cancel up to 4 hours before class.

**Expected observations**
- Select the fitness/class-booking template.
- Extract class schedule, capacity and cancellation cutoff with verified source quotes.
- Keep membership credits/payment, instructor permissions, waitlist and notification channels unresolved if absent.

### T17 — Inventory management template

**Input**

> Build an inventory management system for 2 warehouses. Track SKUs, barcodes, stock levels, low-stock alerts and stock adjustments.

**Expected observations**
- Select inventory management.
- Extract two warehouses, SKU/barcode identifiers, stock levels, alerts and adjustments.
- Ask about units of measure, opening stock, roles and audit history where not specified.
- Do not apply inventory-only gaps to unrelated project categories.

### T18 — Analytics dashboard template

**Input**

> Create an analytics dashboard showing monthly revenue, active users and conversion rate from Stripe and GA4 data. Refresh daily. Managers can export CSV.

**Expected observations**
- Select dashboard.
- Extract KPIs, named data sources, daily refresh and CSV export.
- Ask how metrics are defined, who can access the dashboard and how missing/late data is handled.
- Do not invent calculations or permissions.

### T19 — API template

**Input**

> Develop a REST API for customer accounts with GET and POST endpoints, OAuth2 authentication, JSON schemas, a 100 requests/minute rate limit and OpenAPI documentation.

**Expected observations**
- Select API.
- Extract endpoints, OAuth2, JSON schemas, rate limit and OpenAPI documentation.
- Ask about consumers, authorization scopes, error contract, versioning, hosting and deployment environments.
- Do not invent endpoint paths or data fields.

### T20 — Customer portal template

**Input**

> Build a customer portal where clients sign in, view invoices and download files. Admins manage accounts; customers can only view their own records.

**Expected observations**
- Select portal.
- Extract client/admin roles, login, invoice viewing, file download and per-customer record restriction.
- Keep account recovery, audit history, notifications, retention and hosting unresolved if not specified.
- Preserve the explicit customer data-visibility constraint.

### T21 — Desktop application template

**Input**

> Build a Windows desktop invoicing application for Windows 11. It must work offline, store drafts locally, sync when online and install using a signed installer.

**Expected observations**
- Select desktop application.
- Extract Windows 11, offline mode, local drafts, later sync and signed installer.
- Ask about data protection, supported Windows versions, update/rollback and distribution.
- Do not assume cloud storage provider or automatic update policy.

### T22 — Mobile application template

**Input**

> Create an Android and iOS mobile app for booking fitness classes. Members can view schedules, reserve classes and cancel bookings.

**Expected observations**
- Select mobile app.
- Extract Android and iOS support, schedule viewing, reservation and cancellation.
- Ask about class capacity, booking windows, cancellation cutoffs, notifications and membership/payment rules.
- Do not classify it as a website or assume push notifications without confirmation.

## Round 3 review record

Use the per-case result record above for T11–T22 as well. Record category selection, source quote validity, applicable missing fields, blocker/question usefulness, editable output, and duration. Do not run all cases repeatedly merely to increase sample count; preserve each run and investigate failures.


### T23 — Same-request feature contradiction

**Input**

> Build a website. Include a contact form. Do not include a contact form.

**Expected observations**
- Preserve both exact instructions as source evidence.
- Mark the contact-form scope decision Unclear rather than choosing the positive or negative instruction.
- Add a critical blocker and a prioritised question asking whether the form is in scope.
- Do not silently remove the contradiction as a simple exclusion.


## Automated structural checks

The evaluation runner now records deterministic checks per case:

- Every Confirmed and Unclear requirement must have an exact source quote contained in the original input.
- Expected project category is checked for each labelled request.
- T11, T12, T13 and T23 include high-risk regression checks for yearless deadlines, deadline conflicts, payment conflicts and feature-scope conflicts.
- T14–T22 check that the selected template exposes expected domain fields.

The report records passed/failed checks and case counts. A structural failure makes the script exit non-zero. These checks do not assess semantic correctness, question usefulness, full gap coverage or user experience. Human review against the expected observations remains mandatory. Preserve the raw output and review failed cases before changing prompts or rules.
