import re


def detect_project_type(text: str) -> str:
    """Classify a request into one of the project's supported checklist types."""
    value = f" {re.sub(r'[^a-z0-9]+', ' ', text.casefold()).strip()} "

    def contains(terms: tuple[str, ...]) -> bool:
        return any(f" {term} " in value for term in terms)

    # Match explicit product types before generic web/mobile platform wording.
    # This prevents an embedded chatbot or extension from being mistaken for a website.
    if contains((
        "browser extension", "chrome extension", "firefox extension",
        "edge extension", "web browser extension", "extension for chrome",
        "extension for firefox",
    )):
        return "browser_extension"

    if contains((
        "ai chatbot", "chatbot", "chat bot", "conversational ai",
        "conversational assistant", "virtual assistant", "customer support bot",
    )):
        return "ai_chatbot"

    if contains((
        "desktop app", "desktop application", "windows application",
        "windows app", "macos app", "mac os app", "linux desktop app",
        "desktop software",
    )):
        return "desktop_app"

    if contains((
        "api service", "backend api", "back end api", "rest api",
        "restful api", "graphql api", "api backend", "backend service",
        "back end service", "web service",
    )):
        return "api_service"

    mobile_terms = (
        "mobile app", "mobile application", "native app", "native mobile app",
        "ios app", "ios application", "android app", "android application",
        "iphone app", "ipad app", "app for android", "app for ios",
        "app for iphone", "app for ipad", "smartphone app",
        "smartphone application", "phone app", "tablet app",
        "tablet application", "app for smartphones", "app for tablets",
    )
    website_terms = (
        "website", "web site", "webpage", "web page", "web app",
        "web application", "web based application", "web portal",
        "browser based application", "browser based app",
        "browser based platform", "browser application", "e commerce site",
        "e commerce website", "ecommerce site", "ecommerce website",
        "online store", "online shop", "storefront", "landing page",
    )

    if contains(mobile_terms):
        return "mobile_app"
    if contains(website_terms):
        return "website"
    return "general_software"
