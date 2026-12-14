"""Conservative, context-aware assessment of client replies."""

import re


_UNCERTAIN_PATTERNS = (
    r"^not sure(?: yet)?$",
    r"^(?:i )?(?:don't|do not) know$",
    r"^(?:we'?ll|we will) decide later$",
    r"^(?:i'?ll|i will) decide later$",
    r"^(?:maybe|perhaps)\\b",
    r"^not decided(?: yet)?$",
    r"^(?:still )?deciding$",
    r"^(?:to be confirmed|tbc|tbd|pending confirmation)$",
    r"^unsure$",
)


def assess_client_answer(question: str, linked_gap: str, answer: str) -> dict:
    """Return resolved unless the reply explicitly communicates uncertainty.

    This deliberately does not reuse original-request vague-term rules: subjective
    preference words can be valid answers when the question asks for a preference.
    """
    normalized = " ".join(str(answer).strip().casefold().split())
    for pattern in _UNCERTAIN_PATTERNS:
        if re.search(pattern, normalized, flags=re.IGNORECASE):
            return {
                "status": "needs_clarification",
                "reason": "The reply does not confirm a definite decision. Please provide a specific answer or confirm that the decision is still pending.",
            }
    return {
        "status": "resolved",
        "reason": "",
    }
