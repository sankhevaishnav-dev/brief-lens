import re

from app.rules.exclusion_detection import is_explicitly_excluded
from app.rules.contradiction_detection import detect_membership_price_conflict


def is_field_applicable(field_name: str, original_text: str) -> bool:
    """Return whether a conditional checklist field is relevant to this request."""
    field = str(field_name).casefold()
    text = str(original_text).casefold()

    if field == "membership_price":
        return bool(re.search(
            r"\b(membership|subscription|member(?:ship)? plan)\b",
            text,
        ))

    if field == "booking_cancellation":
        return bool(re.search(
            r"\b(fitness class(?:es)?|class booking|book(?:ing)? (?:a )?class(?:es)?|"
            r"reserve (?:a )?class(?:es)?|appointment booking|book(?:ing)? appointments?|"
            r"appointment scheduling|schedule appointments?)\b",
            text,
        ))

    if field in {
        "class_capacity", "class_schedule_details", "notification_channels",
    }:
        return bool(re.search(
            r"\b(fitness class(?:es)?|class booking|book(?:ing)? (?:a )?class(?:es)?|"
            r"reserve (?:a )?class(?:es)?)\b",
            text,
        ))

    if field in {
        "inventory_units", "low_stock_thresholds", "stock_adjustments",
        "inventory_audit_history", "inventory_reports",
    }:
        return bool(re.search(
            r"\b(inventory|warehouse|stock levels?|stock management|stock tracking|"
            r"low[- ]stock|incoming and outgoing items)\b",
            text,
        ))

    if "booking" in field or "reservation" in field:
        return bool(re.search(r"\b(table booking|table reservation|restaurant reservation|book a table|reserve a table)\b", text))

    if "design" in field or "aesthetic" in field or "visual style" in field:
        # Design preferences are unresolved for every website request, not
        # only when the client already uses a subjective style adjective.
        return bool(re.search(
            r"\b(website|web site|webpage|web page|portfolio site|business site|e-commerce site|online store)\b",
            text,
        ))

    if "purpose" in field:
        # A named product domain already states what the software is for.
        # Keep this gap only when the request does not describe a purpose.
        return not bool(re.search(
            r"\b(inventory management|stock management|warehouse management|"
            r"class booking|appointment scheduling|booking management|"
            r"restaurant ordering|order management|customer relationship management|"
            r"project management|accounting|payroll|school management|clinic management)\b|"
            r"\b(?:system|software|application|app|platform|tool)\s+for\b",
            text,
        ))

    if "payment" in field or "checkout" in field:
        if is_explicitly_excluded("online ordering", original_text) and not re.search(
            r"\b(payment|payments|checkout)\b", text
        ):
            return False
        return bool(re.search(
            r"\b(e[ -]?commerce|online store|web ?shop|checkout|"
            r"online payments?|payment processing|online ordering|online orders?|"
            r"order online|accept payments?)\b",
            text,
        ))

    if "delivery" in field or "pickup" in field or "shipping" in field:
        if is_explicitly_excluded("online ordering", original_text) and not re.search(
            r"\b(delivery|pickup|pick up|shipping|fulfilment|fulfillment)\b", text
        ):
            return False
        return bool(re.search(
            r"\b(e[ -]?commerce|online store|web ?shop|online ordering|online orders?|"
            r"order online|delivery|pickup|pick up|shipping|fulfilment|fulfillment)\b",
            text,
        ))

    return True


def detect_missing_fields(
    extracted_data: dict,
    checklist: dict,
    original_text: str = "",
) -> list:
    """Find applicable checklist fields that are missing from extracted data."""
    missing_fields = []

    for field in checklist.get("fields", []):
        field_name = field.get("field")
        label = field.get("label", field_name)

        if not is_field_applicable(field_name, original_text):
            continue

        value = extracted_data.get(field_name)

        # Explicit source evidence can close fields even when the model leaves
        # the corresponding project_details value blank. This prevents a long
        # feature list or a named content owner from being reported as missing.
        if field_name in {"features", "required_features"} and re.search(
            r"\b(homepage|product listing|product detail|shopping cart|wishlist|"
            r"product search|filters?|reviews?|order tracking|admin dashboard|"
            r"registration|secure login|payment gateway|notifications?|analytics|"
            r"inventory management|sales reports|task assignment|progress tracking|"
            r"table booking|table reservations?|restaurant reservations?|book a table|"
            r"reserve a table|appointment booking|appointment scheduling)\b",
            source_text := str(original_text).casefold(),
        ):
            value = "Explicit features stated in the original request"

        if field_name in {"content_owner", "content_provider", "content_responsibility"} and re.search(
            r"\b(?:the )?(?:business|client|customer|we|i)\s+will\s+provide\b.{0,160}\b(content|images?|descriptions?|branding|copy|text|materials?)\b|"
            r"\b(content|images?|descriptions?|branding|copy|text|materials?)\b.{0,100}\bprovided by\s+(?:the )?(?:business|client|customer)\b",
            str(original_text),
            re.IGNORECASE | re.DOTALL,
        ):
            value = "Content provider explicitly stated in the original request"

        # A model repeating "table booking" is not enough to resolve the
        # booking workflow. Require source evidence for capacity, availability,
        # and booking lifecycle rules before closing this decision.
        source = str(original_text).casefold()
        if field_name in {"booking_details", "table_booking_details", "reservation_details"} and re.search(
            r"\b(table booking|table reservation|restaurant reservation|book a table|reserve a table)\b",
            source,
        ):
            party_rules_defined = bool(re.search(
                r"\b(party sizes?|parties of \d+|number of (?:guests|people)|guest capacity|"
                r"maximum (?:guests|people)|seating capacity|groups? of \d+)\b",
                source,
            ))
            availability_defined = bool(re.search(
                r"\b(available dates?|dates? and time slots?|time slots?|booking hours?|"
                r"reservation times?|availability calendar|available times?)\b",
                source,
            ))
            lifecycle_rules_defined = bool(re.search(
                r"\b(booking confirmation|confirmation (?:email|message|rule)|"
                r"cancellation rules?|cancellation policy|cancel(?:lation)? deadline|"
                r"no[- ]show policy|deposit requirements?)\b",
                source,
            ))
            if not (party_rules_defined and availability_defined and lifecycle_rules_defined):
                value = ""

        # Online ordering does not determine either the payment policy or the
        # fulfilment method. Do not let an AI guess in project_details hide
        # these unresolved decisions; only explicit source wording closes them.
        source = str(original_text).casefold()
        if field_name in {"payment_method", "payment"} and re.search(
            r"\b(e[ -]?commerce|online store|web ?shop|online ordering|online orders?|order online)\b",
            source,
        ):
            explicit_payment = re.search(
                r"\b(online payments?|cash|credit card|debit card|card payments?|"
                r"cash on delivery|pay on delivery|bank transfer|upi|payment gateway|"
                r"wallet payments?)\b",
                source,
            )
            payment_still_undecided = re.search(
                r"\b(payment(?: method| policy)?|online payments?|cash on delivery|"
                r"pay on delivery|cash|credit card|debit card|card payments?|bank transfer|"
                r"upi|payment gateway|wallet payments?)\b.{0,35}\b(undecided|to be decided|"
                r"not decided|not yet chosen|pending|tbd)\b",
                source,
            )
            if not explicit_payment or payment_still_undecided:
                value = ""
            else:
                value = "Payment method explicitly stated in the original request"

        if field_name in {"delivery_pickup", "delivery_options", "fulfilment", "fulfillment"} and re.search(
            r"\b(e[ -]?commerce|online store|web ?shop|online ordering|online orders?|order online)\b",
            source,
        ):
            explicit_fulfilment = re.search(
                r"\b(delivery|pickup|pick up|shipping|collection|fulfilment|fulfillment)\b",
                source,
            )
            fulfilment_still_undecided = re.search(
                r"\b(delivery|pickup|pick up|shipping|collection|fulfilment|fulfillment)\b"
                r".{0,35}\b(undecided|to be decided|not decided|not yet chosen|pending|tbd)\b",
                source,
            )
            if not explicit_fulfilment or fulfilment_still_undecided:
                value = ""

        if field_name in {"acceptance_criteria", "completion_criteria"} and re.search(
            r"\b(?:considered complete when|project is complete when|complete when|"
            r"finished when|done when|acceptance criteria|completion criteria|"
            r"definition of done)\b",
            source,
        ):
            value = "Completion criteria explicitly stated in the original request"

        if field_name == "membership_price":
            # A conflicting source price always remains unresolved.
            price_conflict = detect_membership_price_conflict(original_text)

            clauses = [
                clause.strip()
                for clause in re.split(
                    r"(?<=[.!?])\s+|[;\n]+",
                    str(original_text),
                )
                if clause.strip()
            ]

            membership_price_resolved = False

            membership_price_pattern = re.compile(
                r"\b(membership|subscription|member(?:ship)? plan)\b"
                r"[^.!?]{0,100}\b(price|pricing|fee|costs?|charges?|"
                r"monthly|per month)\b"
                r"|\b(price|pricing|fee|costs?|charges?|monthly|per month)\b"
                r"[^.!?]{0,100}\b(membership|subscription)\b",
                re.IGNORECASE,
            )

            amount_pattern = re.compile(
                r"(?:\u20b9|\bRs\.?\s*|\bINR\s*)\s*\d[\d,]*"
                r"|\b\d[\d,]*\s*(?:/\s*month|per month|monthly)\b",
                re.IGNORECASE,
            )

            undecided_pattern = re.compile(
                r"\b(undecided|to be decided|not decided|"
                r"not yet chosen|pending|tbd)\b",
                re.IGNORECASE,
            )

            for clause in clauses:
                if (
                    membership_price_pattern.search(clause)
                    and amount_pattern.search(clause)
                    and not undecided_pattern.search(clause)
                ):
                    membership_price_resolved = True
                    break

            if price_conflict or not membership_price_resolved:
                value = ""
            else:
                value = (
                    "Membership subscription price explicitly stated "
                    "in the original request"
                )

        is_missing = (
            value is None
            or (
                isinstance(value, str)
                and (
                    not value.strip()
                    or value.strip().upper() == "TBC"
                )
            )
            or (isinstance(value, (list, dict)) and len(value) == 0)
        )

        if field_name == "inventory_reports":
            # A generic request to generate reports does not specify how
            # reports should be formatted or how often they should run.
            report_format_defined = bool(re.search(
                r"\b(pdf|csv|excel|spreadsheet|dashboard|json)\b",
                str(original_text).casefold(),
            ))
            report_frequency_defined = bool(re.search(
                r"\b(daily|weekly|monthly|quarterly|annually|real[- ]time|"
                r"every day|every week|every month|scheduled)\b",
                str(original_text).casefold(),
            ))
            if not (report_format_defined and report_frequency_defined):
                is_missing = True

        if is_missing:
            missing_fields.append({
                "field": field_name,
                "label": label,
                "critical": field.get("critical", False),
                "status": "TBC"
            })

    return missing_fields
