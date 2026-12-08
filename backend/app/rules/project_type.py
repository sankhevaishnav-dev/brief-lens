import re


def detect_project_type(text: str) -> str:
    """Classify a request into one of the project's supported checklist types."""
    value = f" {re.sub(r'[^a-z0-9]+', ' ', text.casefold()).strip()} "

    # Prefer explicit mobile-platform language over website references.
    mobile_terms = (
        "mobile app",
        "mobile application",
        "native app",
        "native mobile app",
        "ios app",
        "ios application",
        "android app",
        "android application",
        "iphone app",
        "ipad app",
        "app for android",
        "app for ios",
        "app for iphone",
        "app for ipad",
        "smartphone app",
        "smartphone application",
        "phone app",
        "tablet app",
        "tablet application",
        "app for smartphones",
        "app for tablets",
    )
    website_terms = (
        "website",
        "web site",
        "webpage",
        "web page",
        "web app",
        "web application",
        "web based application",
        "web portal",
        "browser based application",
        "browser based app",
        "browser based platform",
        "browser application",
        "e commerce site",
        "e commerce website",
        "ecommerce site",
        "ecommerce website",
        "online store",
        "online shop",
        "storefront",
        "landing page",
    )

    if any(f" {term} " in value for term in mobile_terms):
        return "mobile_app"
    # Explicit writing work takes precedence over a website mention such as "website copy".
    if any(term in value for term in ("write ", "writing ", "copywriting", "blog writing", "article writing", "website copy", "technical writing", "documentation")):
        return "content_writing"

    if any(term in value for term in ("graphic design", "logo design", "brand identity", "visual identity", "brand design")):
        return "graphic_design"
    if any(term in value for term in ("content writing", "copywriting", "blog writing", "article writing", "website copy", "technical writing", "documentation")):
        return "content_writing"
    if any(term in value for term in ("marketing campaign", "social media campaign", "advertising campaign", "seo campaign", "digital campaign")):
        return "marketing_campaign"
    if any(f" {term} " in value for term in website_terms):
        return "website"


    return "general_software"
