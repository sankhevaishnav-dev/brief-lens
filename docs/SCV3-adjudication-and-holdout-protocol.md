# SCV3 independent adjudication and holdout protocol

**Status: NOT STARTED — no independent labels or holdout results are claimed.**

This protocol supplements `SCV3-labelled-benchmark.md`. The 38 rows are candidate cases with proposed labels, not a frozen gold standard. Existing diagnostic results remain diagnostic and must not be relabelled as holdout results.

## 1. Roles and separation

- **Benchmark author / detector developer:** may explain the schema, but must not fill the independent-review fields or resolve disagreements alone.
- **Reviewer 1 and Reviewer 2:** two people independently review every case without seeing each other's decision. They may see the proposed label and rationale only after recording an initial blind decision if practical; preferably provide them the case text and category first.
- **Adjudicator:** resolves disagreements, records the reason, and freezes the final label set. This should not be the person who tuned the detector against the diagnostic outputs.
- **Evaluator:** runs the frozen detector against the frozen labels and preserves raw outputs.

If only one independent reviewer is available, record that limitation explicitly. Do not describe single-reviewer labels as dual-adjudicated.

## 2. Review the 38 candidate cases

Use `SCV3-independent-label-review.csv` as the case list and `SCV3-dual-review-template.csv` for independent decisions.

For each case, each reviewer records:
- `conflict` only when the same requirement, entity, actor, time, or context has mutually incompatible states;
- `negative` when requirements are compatible, additive, role-specific, uncertain, or merely exclude an alternative;
- `revise` when the proposed binary label or wording is ambiguous or the case tests a different concept;
- a short rationale identifying the exact requirement pair and why it is or is not incompatible.

Do not force ambiguous cases into conflict/negative. Revise or exclude them before freezing, and document the change. Keep original candidate text and proposed labels in version history.

### Important distinction: conflict vs requested change

A client reply that changes a prior confirmed requirement may be a **change requiring reconciliation**, not necessarily a logical contradiction. In particular, R01–R05 should be reviewed against the intended product behavior:
- If the detector's task is to flag any change to a previously confirmed value for human reconciliation, label this as a change/reconciliation event.
- If the detector's task is strictly logical incompatibility, do not automatically count every later client revision as a contradiction.
- Keep this category separate from single-text contradiction detection unless the evaluator explicitly defines a paired-history task.

## 3. Freeze and integrity

Before any new detector tuning:
1. Complete both independent reviews and adjudication.
2. Resolve, revise, or exclude disputed cases; record reviewer IDs, dates, rationale, and final version.
3. Commit the adjudicated labels and calculate a SHA-256 checksum of the frozen label file.
4. Tag the detector commit and benchmark version used for evaluation.
5. Save raw per-case predictions, errors, unsupported cases, environment, timestamp, and full commit SHA.
6. Do not change rules, labels, thresholds, or case wording after seeing holdout predictions. Any subsequent tuning requires a new holdout set.

The existing 38 cases have already been inspected during development and must **not** be described as an unbiased holdout, even after adjudication. They can become an adjudicated diagnostic benchmark.

## 4. Create a genuinely blind holdout

After the detector implementation is frozen:
- An independent reviewer who has not tuned the detector creates a new holdout set from distinct source prompts/scenarios. Do not merely paraphrase the 38 visible candidates.
- The reviewer stores input cases and gold labels separately from the developer-facing repository until the evaluation commit is fixed.
- Include positive conflicts, hard negatives, role-specific requirements, negation, uncertainty, same-entity/date comparisons, and paired client-reply history. Define category coverage before running.
- The evaluator runs the frozen commit once, then reveals labels and computes metrics.
- If holdout examples or labels are disclosed to the developer and used to tune, retire that set from holdout use and create a new one.

A sealed file in the same public PR is not blind. Access separation is required.

## 5. Metric definitions and reporting

Report denominators and units, not percentages alone:
- **Field-level precision:** TP / (TP + FP).
- **Field-level recall:** TP / (TP + FN).
- **Field-level F1:** 2TP / (2TP + FP + FN).
- **Case-level false-positive rate:** negative cases with any predicted conflict / all evaluated gold-negative cases.
- **Unsupported:** cases with no validated adapter; list them by category and exclude them from scored denominators, never count them as correct negatives.
- **Gap coverage:** adjudicated applicable missing fields detected / all adjudicated applicable missing fields.
- **Quote literal presence:** source quote is an exact substring of the original request / quote checks.
- **Semantic quote support:** independently adjudicated claims entailed by the cited source span and context / semantic quote checks.

Literal substring presence is not semantic support. A broad quote may contain the words yet fail to support the specific claim. Keep quote checks separate from gap coverage and conflict metrics. Record analysis failures separately; they are not true negatives.

## 6. Required evidence before accuracy claims

Do not claim broad accuracy until:
- labels have independent review and disagreements are resolved;
- the detector and benchmark versions are frozen;
- a genuinely blind holdout has been run once against the frozen implementation;
- all confusion-matrix numerators and denominators, unsupported categories, and failures are reported;
- gap and quote metrics have independent case-level annotations;
- raw outputs and reproducible run metadata are retained.

Until then, use wording such as **“candidate diagnostic evaluation”**, **“adjudication pending”**, and **“unsupported by current adapter”**.
