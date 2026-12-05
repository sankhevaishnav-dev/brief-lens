
def verify_requirement_quotes(original_text: str, requirements: list):
    """
    Verify source quotes using literal exact substring matching.
    Unsupported Confirmed requirements are downgraded.
    """

    for requirement in requirements:
        quote = requirement.get("source_quote", "")

        if isinstance(quote, str) and quote and quote in original_text:
            requirement["verification_status"] = "quote_found"

        else:
            requirement["verification_status"] = "quote_not_found"

            if requirement.get("status") == "Confirmed":
                requirement["status"] = "Unclear"

            requirement["reason"] = (
                "The source quote could not be verified "
                "against the original request."
            )

    return requirements
