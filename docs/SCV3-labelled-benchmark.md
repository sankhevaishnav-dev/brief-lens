# SCV3 — proposed labelled conflict benchmark

**Version:** SCV3 (38 cases)  
**Status:** Labels drafted from the Round 3 execution roadmap; freeze requires independent review by a second team member before any detector tuning. This document is a test specification, not a measured result.

## Label definitions
- `conflict`: two requirements are explicitly incompatible and require clarification.
- `negative`: statements are compatible, additive, role-specific, uncertain, or merely exclude an alternative; the detector should not report a conflict.
- Client-reply cases are paired-history scenarios. The current single-text scope detector cannot evaluate the prior/reply relationship without an adapter that passes both records.
- Date, ordering/payment, authentication and integration cases are proposed coverage. Do not claim support merely because they are included in this dataset.

## Frozen case candidates

| ID | Category | Input / context | Expected | Rationale |
|---|---|---|---|---|
| D01 | dates | Build the site by 10 June 2027. Launch must happen by 20 June 2027. | negative | Build and launch are sequential milestones with compatible dates. |
| D02 | dates | The same first release is due on 1 August 2027. The client says that first release is due on 15 August 2027 instead. | conflict | Two incompatible deadlines for the same release. |
| D03 | dates | Finish design by 5 May 2027 and launch by 20 May 2027. | negative | Sequential milestones are compatible. |
| D04 | dates | The project starts on 1 April 2027 and must be completed within six weeks. | negative | Start date and duration are compatible. |
| D05 | dates | The client first asks for delivery on 10 July, then confirms 10 July is the final agreed date. | negative | A repeated consistent date is not a conflict. |
| S01 | scope | Include online ordering. Online ordering must not be included. | conflict | Explicit include/exclude. |
| S02 | scope | Users must log in to view their account. The account area must also be accessible without user login. | conflict | Opposing access requirements for the same account area. |
| S03 | scope | Include table booking. Table booking is not required. | conflict | Opposing booking scope. |
| S04 | scope | Provide delivery. Delivery must be excluded from launch scope. | conflict | Opposing delivery scope. |
| S05 | scope | The app must support appointment cancellation. Users must not be allowed to cancel appointments. | conflict | Opposing cancellation rules. |
| S06 | scope | No online payment is required. Online ordering is required. | negative | Ordering does not necessarily imply online payment. |
| O01 | ordering-payment-delivery | Customers can place orders online and pay by card. | negative | Ordering and payment are compatible. |
| O02 | ordering-payment-delivery | Customers can place orders online. Online ordering must be excluded. | conflict | Opposing ordering instructions. |
| O03 | ordering-payment-delivery | Offer pickup only; do not offer delivery. | negative | Explicitly constrained, internally consistent. |
| O04 | ordering-payment-delivery | Offer both delivery and pickup. | negative | Two compatible fulfilment methods. |
| O05 | ordering-payment-delivery | Online payment must be enabled. Online payment must remain disabled. | conflict | Opposing payment policy. |
| O06 | ordering-payment-delivery | Customers may browse products online; checkout will happen in store. | negative | Browsing and in-store checkout are compatible. |
| A01 | authentication-access | A customer account is mandatory. The site must not require accounts. | conflict | Opposing account requirements. |
| A02 | authentication-access | Staff must sign in to the admin area. Customers can browse without signing in. | negative | Different user roles; compatible. |
| A03 | authentication-access | Use single sign-on for staff. Do not add customer login. | negative | Different access populations; compatible. |
| A04 | authentication-access | Every page must require authentication. Public access without sign-in is required for every page. | conflict | Opposing access requirements for the same pages. |
| I01 | integration-platform | Integrate with Salesforce. External CRM integrations are excluded. | conflict | Opposing integration scope. |
| I02 | integration-platform | Deploy on Vercel. Do not use Netlify. | negative | One platform selected; alternative excluded. |
| I03 | integration-platform | Integrate with Stripe. Do not integrate with PayPal. | negative | Distinct providers; compatible. |
| I04 | integration-platform | The system must integrate with the external ERP. No external integrations are allowed. | conflict | Opposing integration requirements. |
| R01 | client-reply-vs-prior | Prior confirmed requirement: five pages. Client reply: reduce the site to three pages. | conflict | New reply contradicts prior confirmed scope. |
| R02 | client-reply-vs-prior | Prior confirmed requirement: no online payment. Client reply: enable online payment. | conflict | New reply contradicts prior payment policy. |
| R03 | client-reply-vs-prior | Prior confirmed requirement: delivery only; pickup is excluded. Client reply: add pickup as well. | conflict | The reply reverses the prior pickup exclusion. |
| R04 | client-reply-vs-prior | Prior confirmed requirement: launch on 10 July. Client reply: launch on 20 July instead. | conflict | New reply changes confirmed date. |
| R05 | client-reply-vs-prior | Prior confirmed requirement: no customer login. Client reply: customer login is mandatory. | conflict | New reply reverses access requirement. |
| N01 | negative-control | Include a contact form and a gallery. | negative | Independent features. |
| N02 | negative-control | No online payment; accept cash on delivery. | negative | Consistent payment exclusion and alternative. |
| N03 | negative-control | The launch date is 10 September 2027. | negative | Single date. |
| N04 | negative-control | Delivery is required, but pickup is optional. | negative | Different fulfilment states; no contradiction. |
| N05 | negative-control | The site must show opening hours and a map. | negative | Compatible content requirements. |
| N06 | negative-control | Staff login is required; public visitors do not need accounts. | negative | Different user groups. |
| N07 | negative-control | Use the existing CRM; no new CRM integration is needed. | negative | No new integration requested. |
| N08 | negative-control | The client has not decided whether online ordering is needed. | negative | Uncertainty is not an explicit conflict. |

## Category counts

| Category | Cases | Count |
|---|---|---:|
| Incompatible dates/deadlines | D01–D05 | 5 |
| Scope include/exclude | S01–S06 | 6 |
| Ordering/payment/delivery | O01–O06 | 6 |
| Authentication/access | A01–A04 | 4 |
| Integration/platform | I01–I04 | 4 |
| Client reply vs prior requirement | R01–R05 | 5 |
| Negative controls | N01–N08 | 8 |
| **Total** | | **38** |

## Execution and integrity rules

1. Have a second reviewer inspect every expected label and rationale. Resolve ambiguous labels before running; preserve any adjudication notes.
2. Keep SCV2 unchanged. SCV3 is a separate benchmark; do not combine historical totals.
3. Run the unchanged detector first and save raw per-case outputs with environment and full commit SHA.
4. Report TP, FP, FN, TN, precision, recall, F1 and false-positive rate. For multi-label cases, count field-level predictions; for binary single-label cases, use case-level counts. Do not mix units in one confusion matrix.
5. Report unsupported categories and analysis failures separately. A detector that has no date/reply adapter has not passed those cases; do not omit them silently.
6. Review false positives and false negatives manually. If rules change after seeing SCV3, preserve the initial run and label any subsequent result as a tuned retest, not an unbiased holdout result.
7. Independently annotate known missing fields and semantic quote support in a separate evaluation. Literal substring presence is not semantic correctness.

## Current implementation boundary

The current deterministic `detect_scope_conflicts` implementation covers a limited set of scope categories (online ordering, delivery, pickup, table booking, authentication, external integrations, and appointment cancellation). It does not currently establish reliable detection for incompatible dates, paired client-reply contradictions, or every payment/platform formulation. SCV3 deliberately exposes these unsupported areas; no performance percentage is claimed by this specification.