import re


def detect_project_type(text: str) -> str:
    """Classify a request into one of the project's supported checklist types."""
    value = re.sub(r"[^a-z0-9]+", " ", text.casefold())

    mobile_terms = (
        "mobile app", "mobile application", "ios app", "android app",
        "iphone app", "ipad app", "app for android", "app for ios",
    )
    website_terms = (
        "website", "web site", "webpage", "web page", "e commerce site",
        "online store", "web portal", "landing page",
    )

    if any(term in value for term in mobile_terms):
        return "mobile_app"
    if any(term in value for term in website_terms):
        return "website"
    return "general_software"
