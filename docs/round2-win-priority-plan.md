# BriefLens — Round 2 win-focused improvement plan

This plan begins after the Round 1 core, optional and future-scope features have been implemented on `round3-all-features`. It uses the judging weights in the problem statement and the three improvement themes from the Round 2 task plan. It is a priority plan, not a claim that the work is complete.

## Round 2 judging priorities

| Judging area | Weight | What judges need to verify |
|---|---:|---|
| Core workflow end-to-end | 30 | A real request becomes an evidence-backed, editable brief with useful gaps, blockers, questions and checklist |
| Technical depth and reliability | 25 | Structured AI output, exact quote verification, deterministic rules, error handling, provider fallback and reproducible tests |
| Progress against plan | 20 | The three planned improvements are demonstrably delivered, with honest evidence and history |
| Three major improvements | 15 | Evidence-backed extraction; gap/blocker detection; human-reviewed editable brief and client questions |
| Usability | 10 | Clear input, understandable report, easy editing/copying, responsive layout and accessible controls |

## Priority 0 — improve the three promised improvements

### 1. Evidence-backed extraction

**Goal:** no unsupported detail should appear as Confirmed.

Work:
- Require exact original-request quotes for Confirmed and Unclear requirements.
- Keep user edits and client follow-up answers in separate provenance fields.
- Downgrade yearless, relative and conflicting deadlines to Unclear/TBC.
- Preserve exclusions, negation and opposing instructions.
- Audit the semantic meaning of quotes, not only substring presence.
- Prevent conflicted features from appearing as settled deliverables or brief details.

Measures:
- Exact quote verification rate on labelled requirements.
- Number of unsupported Confirmed items.
- Number of negation or date regressions.
- Human review of every failed case.

### 2. Gap and blocker detection

**Goal:** every relevant missing decision is visible, prioritised and linked to a useful question.

Work:
- Verify the checklist fields for all 11 project categories.
- Compare expected fields with generated missing fields and project details.
- Tune applicability rules to avoid irrelevant gaps.
- Ensure exclusions do not hide contradictions.
- Keep high-impact unresolved decisions visible even when a generic rule would otherwise filter them.
- Evaluate question relevance and whether the question resolves the linked gap.

Measures:
- Gap coverage = expected applicable gaps correctly surfaced / total expected applicable gaps.
- False-positive gap rate = irrelevant gaps surfaced / total surfaced gaps.
- Critical blocker recall on labelled cases.
- Human usefulness rating for client questions.

### 3. Human-reviewed editable brief and questions

**Goal:** users can understand, correct and safely use the generated brief.

Work:
- Keep blank brief fields as explicit TBC.
- Make source evidence, AI interpretation, user edits and client answers visibly distinct.
- Ensure answers update the correct gap and readiness score without rewriting original evidence.
- Keep unresolved conflicts visible after follow-up.
- Test copy, PDF, CSV, calendar, version history and restore.
- Improve mobile layout, keyboard navigation, labels, focus indicators and contrast.

Measures:
- End-to-end completion rate in observed tests.
- Number of edits needed before a user considers the brief usable.
- Copy/export success rate.
- Accessibility and responsive test checklist completion.

## Priority 1 — reliability and technical depth

- Test Gemini primary, alternate Gemini model and configured Groq fallback independently.
- Test provider timeouts, malformed JSON, rate limits and empty responses.
- Ensure the UI presents recoverable errors and does not lose the original request.
- Test SQLite save/retrieve/update/delete and version history after a Render redeploy using a persistent disk.
- Verify bearer-token handling, private backup import/export and deletion.
- Keep logs free of provider secrets, bearer tokens and unnecessary client content.
- Measure request latency by case and provider; report median and p95 when sample size supports it.

## Priority 2 — usability and demo polish

- Test desktop, tablet and mobile widths.
- Run keyboard-only navigation through analysis, editing, client response and exports.
- Check contrast, visible focus, form labels and screen-reader names.
- Remove confusing duplicate status labels and make TBC / Unclear / Confirmed visually distinct.
- Keep the original request easy to compare with generated requirements.
- Prepare a deterministic demo request that exercises quote evidence, one unresolved blocker, an explicit exclusion and a client follow-up.

## Evaluation protocol

The labelled runner contains 23 cases. Use a non-overwriting output filename and preserve each run. For every run:
1. Record model, date, commit, case count and provider errors.
2. Review all Confirmed and Unclear quotes against the exact input.
3. Review project category and applicable template fields.
4. Inspect T11–T13 and T23 conflict/deadline checks.
5. Compare each case with `docs/evaluation-set.md`.
6. Record numerator, denominator and sample size for every metric.
7. Keep structural checks separate from semantic quality and user feedback.

Do not describe the target quote/gap metrics as achieved until measured. Do not average a failed or errored case into a success rate. Avoid repeatedly running the same cases without a code or prompt change.

## Release gates before deployment

- [ ] Local Windows backend tests pass.
- [ ] Local frontend lint and build pass.
- [ ] 23-case evaluation reviewed; failures triaged.
- [ ] Browser end-to-end flows pass.
- [ ] Render persistent disk configured and redeploy persistence tested.
- [ ] Privacy, accessibility, limitations and team contributions documented.
- [ ] Judge demo can be completed from a clean browser session.
- [ ] Vercel work remains last priority.
