# BriefLens testing record

## Automated backend tests

**Reported date:** 7 December 2026  
**Reported result:** 56 passed, 0 failed  
**Commit:** `3302dda` on `fix/round2-evaluation-followups`  
**Runtime:** 1.73 seconds; one third-party OpenTelemetry deprecation warning  
**Environment:** Local Windows backend virtual environment, Python 3.12.10, pytest 9.2.0  
**Command:**

```powershell
.\venv\Scripts\python.exe -m pytest
```

This result was reported by the project developer from the local terminal run. The captured output collected 56 tests and reported 56 passed, 0 failed. Do not interpret passing unit tests as proof of production reliability or model accuracy.

Coverage represented in the current backend suite includes:
- Website request classification.
- Android app request classification.
- iOS app request classification.
- General software fallback.
- Mobile-app precedence when a website is also mentioned.
- Case-insensitive matching.
- Explicit feature exclusions and contrastive clauses, including delivery, online ordering and table booking.
- Project-specific gap applicability and conditional booking/payment/delivery fields.
- Request-vocabulary validation for software systems and automation/workflow requests.
- Quote verification, vague-term detection, question-to-gap linking and blocker filtering.

Question-generation tests cover deadline clarification, deduplication, preserving existing questions, multiple blockers, empty labels, blockers absent from missing fields, and mobile-app-specific questions.

## Required labelled evaluation set

The Round 2 task plan calls for at least ten manually labelled requests. The following are test scenarios, not measured results. Record actual outputs before marking any case as passed.

| ID | Input scenario | Expected checks |
|---|---|---|
| T01 | 3-page portfolio website with contact form | Extract explicit page count and contact form with valid quotes |
| T02 | Modern website needed quickly | Flag vague wording; do not invent scope |
| T03 | E-commerce website | Detect missing decisions using website checklist |
| T04 | Bakery website, modern look, online orders, by next month | Preserve quoted facts; clarify style and relative date; identify relevant gaps |
| T05 | Website with no online payment functionality | Preserve exclusion; do not ask for an unnecessary payment provider |
| T06 | 5-page website, blog, contact form, by 15 December | Extract each explicit detail with exact quote |
| T07 | Simple, premium design | Mark subjective wording unclear and request concrete preferences |
| T08 | Restaurant website with table booking | Extract booking requirement and relevant missing booking details |
| T09 | Website for a business | Identify substantial gaps without fabrication |
| T10 | Greeting or unrelated text | Return helpful input validation rather than performing analysis |

## Additional edge cases

- Empty, whitespace-only, minimum-length and maximum-length input.
- Very long input and request-size boundaries.
- Repeated or semantically duplicate requirements.
- Conflicting deadlines and contradictory requirements.
- Quote case, punctuation and whitespace variations.
- Missing/fabricated quote returned by the model.
- Gemini unavailable, timeout, quota/rate limit and malformed response.
- Explicit exclusions expressed in different wording/order.
- Mobile-app and general-software checklist selection.
- Editing the brief and confirming copied text reflects edits.
- Copy brief/checklist/questions in the deployed browser.
- Keyboard-only and narrow mobile layout usability.

## Metrics — not yet measured

Do not report targets as achieved results. For each manually labelled test, record the input, expected Confirmed/Unclear/Missing results, actual output, quote validity, missed gaps, invented claims, irrelevant/duplicate questions and pass/fail.

- **Quote verification:** Confirmed items with valid exact quotes ÷ all Confirmed items in the labelled set. Round 1 target: 100%.
- **Gap coverage:** Known missing fields detected ÷ all known missing fields in the labelled set. Round 1 target: at least 90%.
- **Processing time:** Submission to completed report. Round 1 target: under one minute under normal conditions.
- **Editable output:** Runs where brief, checklist and questions are editable/copyable ÷ all test runs. Round 1 target: 100%.
- **User feedback:** Record actual participant count and anonymised feedback; the plan's five-participant figure is an aim, not a result.

## Production verification status

The project team previously reported that the production frontend loaded and analysis completed. A fresh, unauthenticated browser test with captured request/response, editing, copy actions, CORS/console checks and screenshots has not been documented here.

Vercel deployment inspection on 6 December 2026:
- Existing production alias `brief-lens-nine.vercel.app` was associated with a READY production deployment.
- New Git-connected preview deployments for the frontend redesign encountered `git_clone_failed` / "There was a permanent problem cloning the repo." This is a deployment-source/integration issue; it does not establish a frontend build failure.
- Re-test deployment after the Git/Vercel connection issue is resolved or deploy using the team's verified CLI workflow.

## Test log template

| Date | Commit/build | Test ID | Expected result | Actual result | Quote valid? | Gap coverage | Invented/irrelevant output | Pass/fail | Defect/retest |
|---|---|---|---|---|---|---|---|---|---|
| YYYY-MM-DD | SHA / URL | T01 | ... | ... | ... | ... | ... | ... | ... |

## Known limitations

Literal quote matching validates exact phrase presence, not whether a requirement is correctly inferred. Phrase-based classification and deterministic language rules can miss paraphrases, negation scope and context. Conflicts require human review. A passing unit-test suite does not replace the labelled evaluation set or live deployment verification.
