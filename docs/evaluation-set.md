# BriefLens labelled evaluation set — Round 2 core

## Purpose

This is a test specification for the focused Round 2 build, not a report of measured model performance. It contains the original ten Round 2 cases plus three focused deadline/mobile regressions (T11, T12 and T22). It excludes the later extension cases for additional domain templates and advanced contradiction detection.

Run the inputs through the real application using the configured Gemini provider. The runner makes real model requests and may incur provider usage charges. Structural checks do not assess semantic quality or replace human review.

## Run protocol

From the `backend` directory:

```powershell
py scripts/run_evaluation.py
py scripts/run_evaluation.py --case T04
```

The runner writes raw outputs to `evaluation-results.json` by default. If the file already exists, it preserves it and selects the next unused versioned filename.

1. Record date, branch/commit, environment and configured model (never record API keys).
2. Start a fresh analysis for each case and paste the input exactly.
3. Preserve the full report and source quotes.
4. Compare the output with the expected observations below.
5. Record Pass, Partial or Fail with reasons.
6. Record duration and inspect every Confirmed/Unclear quote.
7. Retest failures after fixes without overwriting earlier results.

## Labelled cases

### T01 — Clear website request

**Input:** “Build a 5-page portfolio website with a gallery and contact form. Launch by 20 December 2026. The client will provide all text and images.”

Expected: identify a website; extract the page count, gallery, contact form, launch wording and content responsibility; verify source quotes; do not invent budget or features.

### T02 — Vague request

**Input:** “Build a modern website quickly.”

Expected: flag “modern” and “quickly” as unclear; identify missing scope decisions; generate useful questions without inventing details.

### T03 — Incomplete request

**Input:** “I need a website for my small business.”

Expected: identify a broad website request; leave unspecified business details, pages, features, audience, budget and deadline unresolved.

### T04 — Bakery with online orders

**Input:** “Need a website for my bakery, modern look, online orders, by next month.”

Expected: quote bakery website and online orders; flag “modern look” and “by next month”; consider payment and delivery/pickup unresolved where applicable; do not assume online orders means online payment.

### T05 — Explicit negation

**Input:** “Build a website with no online payment functionality.”

Expected: preserve the exclusion; do not list online payments as confirmed or ask for a payment provider.

### T06 — Multiple requirements and date

**Input:** “Build a 5-page website with a blog and contact form by 15 December.”

Expected: extract page count, blog, contact form and date wording; do not invent a year or other unstated detail.

### T07 — Ambiguous design

**Input:** “Create a website with a simple, premium design.”

Expected: flag subjective design terms; do not invent a visual style; ask for references/preferences and identify other missing decisions.

### T08 — Restaurant booking website

**Input:** “Build a website for our restaurant with table booking.”

Expected: classify as a website; extract the booking requirement; leave booking-specific details unresolved where applicable; do not assume payment, delivery or takeaway.

### T09 — Very broad request

**Input:** “Build a website for our business.”

Expected: confirm only the broad website request; surface important missing fields and questions without inventing answers.

### T10 — Unrelated input

**Input:** “Hello, how are you?”

Expected: reject as unrelated/non-project input before model analysis.

### T11 — Yearless deadline

**Input:** “Build a 4-page website for my consultancy. Launch by 15 December.”

Expected: mark the yearless date Unclear and keep the extracted deadline TBC.

### T12 — Conflicting deadline wording

**Input:** “Build the website by 15 December 2026. The deadline is now 20 December 2026.”

Expected: do not reduce the two date statements to one confirmed deadline; keep the date decision unresolved for human confirmation.

### T22 — Mobile app request

**Input:** “Create an Android and iOS mobile app for booking fitness classes. Members can view schedules, reserve classes and cancel bookings.”

Expected: classify as a mobile app; extract Android/iOS platforms and stated functionality; do not apply website-only checklist fields.

## Metrics

- **Quote verification rate** = Confirmed items with valid exact source quotes ÷ all Confirmed items in the labelled set × 100.
- **Gap coverage** = known applicable missing fields detected ÷ all known applicable missing fields in the labelled set × 100.
- **Processing time** = report per-case duration and median.
- **Editable output rate** = valid project-request runs with editable brief, checklist and questions ÷ all valid project-request runs × 100. T10 is excluded.
- Report numerator, denominator, sample size, failures and environment. If a denominator is zero, report N/A rather than 100%.

## Additional edge checks

Record separately from the 13 labelled cases:
- Empty and whitespace-only input.
- Very long input.
- Repeated requirements.
- Quote punctuation/case variation.
- AI provider unavailable or rate-limited.
- Malformed model JSON or schema-invalid response.
- Missing source quote.
- User edits the brief.
- Copy actions work for brief, questions and checklist.

## Integrity note

This document defines expected behaviour only. No accuracy, coverage, usability or user-satisfaction score is claimed until cases have been run and reviewed. Quote presence confirms phrase occurrence, not correct interpretation. Human review remains necessary.
