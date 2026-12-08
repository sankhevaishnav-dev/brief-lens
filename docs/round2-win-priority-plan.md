# BriefLens — Round 2 win-focused improvement plan

This plan is limited to the Round 2 Build requirements in the problem statement and the P0/P1 priorities in the Round 2 task plan. It does not include later/stretch features.

## Round 2 judging priorities

| Judging area | What judges need to verify |
|---|---|
| Functional product | One pasted request becomes an evidence-backed, editable brief with gaps, blockers, questions and checklist |
| Technical depth and reliability | AI output validation, exact quote checks, deterministic rules, provider fallback and reproducible tests |
| Progress against plan | The three major improvement themes are demonstrably delivered with honest evidence |
| Usability | Clear input, understandable report, easy editing/copying, responsive layout and accessible controls |

## Priority 0 — three major improvements

### 1. Evidence-backed extraction

**Goal:** no unsupported detail should appear as Confirmed.

- Require source quotes for Confirmed and Unclear requirements.
- Verify quotes against the exact original request.
- Downgrade unsupported Confirmed items.
- Keep yearless and relative deadlines unresolved.
- Preserve explicit exclusions and negation.
- Keep user edits distinguishable from source-backed details.
- Human-review ambiguous wording; quote presence alone does not prove meaning.

Measures:
- Exact quote verification rate on labelled requirements.
- Number of unsupported Confirmed items.
- Date, negation and quote regression results.

### 2. Gap and blocker detection

**Goal:** relevant missing decisions are visible, prioritised and linked to useful questions.

- Verify the website, mobile-app and general-software checklist fields.
- Compare expected fields with generated missing fields and project details.
- Tune applicability rules to avoid irrelevant gaps.
- Ensure explicit exclusions do not appear as missing requirements.
- Keep critical blockers visible independently of other summary counts.
- Evaluate whether each question resolves its linked gap.

Measures:
- Gap coverage = expected applicable gaps correctly surfaced / total expected applicable gaps.
- False-positive gap rate = irrelevant gaps surfaced / total surfaced gaps.
- Critical blocker recall on labelled cases.
- Human usefulness rating for client questions.

### 3. Human-reviewed editable brief and questions

**Goal:** users can understand, correct and safely use the generated brief.

- Keep blank brief fields explicitly marked TBC.
- Make source evidence and AI interpretation visible.
- Keep edits distinguishable from source-verified facts.
- Ensure the editable brief uses only confirmed details; unresolved values remain TBC.
- Test the three core copy actions: brief, checklist and client questions.
- Improve mobile layout, keyboard navigation, labels, focus indicators and contrast.

Measures:
- End-to-end completion rate in observed tests.
- Number of edits needed before a user considers the brief usable.
- Copy-action success rate.
- Accessibility and responsive test checklist completion.

## Priority 1 — reliability and technical depth

- Test Gemini primary, alternate Gemini model and configured Groq fallback independently.
- Test provider timeouts, malformed JSON, rate limits and empty responses.
- Ensure the UI presents recoverable errors and does not lose the original request.
- Keep logs free of provider secrets and unnecessary client content.
- Measure request latency by case and provider; report median and p95 only when sample size supports it.
- Run the 13-case labelled evaluation and review every output against the expected observations.
- Keep structural checks separate from semantic quality and user feedback.

## Priority 2 — usability and demo polish

- Test desktop, tablet and mobile widths.
- Run keyboard-only navigation through analysis, editing and copy actions.
- Check contrast, visible focus, form labels and screen-reader names.
- Make TBC, Unclear and Confirmed visually distinct.
- Keep the original request easy to compare with generated requirements.
- Prepare a deterministic demo request with quote evidence, unresolved blockers and an explicit exclusion.

## Release gates before deployment

- [ ] Current-branch Windows backend tests pass.
- [ ] Current-branch frontend lint and build pass.
- [ ] 13-case evaluation reviewed; failures triaged.
- [ ] Browser end-to-end core workflow passes.
- [ ] Privacy, accessibility, limitations and team contributions documented.
- [ ] Judge demo can be completed from a clean browser session.
- [ ] Deployment changes remain last priority.
