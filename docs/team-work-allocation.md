# Round 3 team work allocation

This allocation follows the role ownership and Round 3 milestone in *BriefLens Document A4*, page 11. The PDF defines planned responsibilities; this document assigns the remaining finish-stage tasks to those roles. It is an allocation, not a claim that every task has already been completed.

## Round 3 milestone

Polish the workflow, accessibility and reliability; document testing, limitations, privacy/security and the future roadmap.

## Work assigned by the documented roles

| Team member | PDF role | Round 3 work assigned | Evidence to produce |
|---|---|---|---|
| Vaishnav Sankhe | Team Leader | Coordinate finish-stage work and integration; own backend/API and AI extraction reliability; review prompt and schema behaviour; coordinate production verification; prepare and deliver the final pitch. | Integrated release checklist; verified API/AI behaviour; production verification notes; final pitch. |
| Disha Poojary | Frontend and UX | Polish request input and report views; make user-edited brief content distinguishable from AI-generated/source-verified content; review editing and copy flows; complete responsive and accessibility review with keyboard, focus, zoom and contrast checks. | UX review notes; edit/copy test evidence; responsive and accessibility findings. |
| Shivraj Yadav | Rules and verification | Review project-type checklists and rule coverage; verify deterministic gap and blocker logic; review exact quote verification, explicit exclusions, conflicting requirements and edge cases. | Checklist/rule review; edge-case results; quote and gap-verification findings. |
| Manya Puthran | Testing and documentation | Maintain the labelled test set and test log; review and record regression/evaluation results; calculate quote-verification and gap-coverage metrics only from item-level annotations; document limitations, privacy/security and future roadmap; maintain the demo script and submission evidence. | Completed test log; metric calculations with numerators/denominators; testing and limitations documentation; demo/submission evidence. |

## Current evidence and remaining work

- Backend automated suite: developer-reported **109 passed, 1 warning** after the payment-conflict clarification regression test on 7 December 2026; exact duration and runtime versions were not supplied.
- Frontend lint and build: developer-reported completed without errors.
- T01–T10: manually reviewed; all ten final outcomes recorded as Pass, with the T04 successful retest used as the final result and the T07 wording issue disclosed.
- Local browser checks: report generation, edit persistence, saved-project persistence, brief copy, keyboard navigation, 200% zoom and a 390 × 844 viewport were reported as working.
- Production: homepage loading and one portfolio AI analysis were reported as working. Production edit/copy checks, captured API/CORS/network evidence and console output remain outstanding.
- Quote-verification and gap-coverage percentages remain uncalculated. The ten case-level Pass outcomes must not be substituted for these metrics.
- Contrast testing and a formal accessibility audit have not been recorded.
- Genuine screenshots or a demo recording still need to be captured from the build used for the demonstration.

## Assignment rule

Owners should record actual outcomes and evidence. A planned task is not complete until its evidence exists. The Team Leader coordinates integration; this does not transfer the specialist work from the other documented roles.
