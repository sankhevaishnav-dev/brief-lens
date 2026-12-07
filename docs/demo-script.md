# BriefLens demo script (2–3 minutes)

Use only the deployed build or local build that has been tested immediately before the demonstration. Do not imply that an unverified control or feature works.

## 1. Introduce the problem (15 seconds)

“Client requests often arrive as short messages. Important details such as scope, deadlines, design preferences and acceptance criteria may be missing or unclear. BriefLens helps turn those messages into a reviewable starting brief without silently filling in the gaps.”

## 2. Analyse the bakery request (45 seconds)

Paste this exact sample:

> Need a website for my bakery, modern look, online orders, by next month.

Run the analysis and show:
- The original request, retained as the source of truth.
- Confirmed requirements and their source quotes (bakery website and online orders).
- Unclear wording (“modern look” and “by next month”) and the reasons clarification is needed.
- Missing decisions such as payment method and delivery/pickup arrangements, where shown by the current result.
- Critical blockers and the client questions linked to those gaps.

Do not claim that online orders automatically means online payment is required or already specified.

## 3. Review, edit and copy (35 seconds)

- Open the editable brief and make one small, clearly identified edit.
- Explain that a user edit is not new source evidence and must not be represented as verified against the original request.
- Demonstrate the deliverables checklist and its completion control.
- Demonstrate Copy Brief, Copy Checklist and Copy Questions only after verifying clipboard behaviour in the demo browser.

## 4. Demonstrate validation (20 seconds)

Submit “Hello, how are you?” and show the helpful validation rejection. Explain that unrelated input is rejected before a Gemini analysis request is made.

## 5. Explain safeguards and limits (25 seconds)

“BriefLens uses Gemini for structured extraction, then applies server-side schema validation, literal source-quote checks and deterministic checklist rules. A matching quote proves that the phrase appears in the request; it does not prove that the interpretation is correct. Human review is still required.”

Disclose that pasted text is sent to Gemini and that drafts/saved projects are stored in the current browser profile's local storage. Advise against entering unnecessary sensitive or confidential information.

## 6. Close with evidence (15 seconds)

Show the repository README, architecture and testing documentation. State the manually reviewed T01–T10 result accurately and distinguish it from uncalculated quote-verification and gap-coverage percentages. Do not claim a metric that has not been calculated.

## Pre-demo checklist

- [ ] Confirm the selected frontend and backend build are running and reachable.
- [ ] Run one fresh bakery analysis and inspect the actual output.
- [ ] Confirm the unrelated-input validation response.
- [ ] Test brief editing and all three copy actions in the browser being used.
- [ ] Confirm the demo browser is not a shared/public profile containing another user's saved workspace.
- [ ] Keep the repository and live URL available.
- [ ] Disclose Gemini, Vercel, Render and the relevant frameworks/libraries.
- [ ] Do not display API keys, environment files, private client data or raw credentials.
