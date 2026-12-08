import re


def detect_project_type(text: str) -> str:
    """Choose the most specific checklist for a project request."""
    value = f" {re.sub(r'[^a-z0-9]+', ' ', text.casefold()).strip()} "

    def has_any(*terms: str) -> bool:
        return any(f" {term} " in value for term in terms)

    # Platform-specific requests take precedence over domain categories.
    if has_any(
        "mobile app", "mobile application", "native app", "native mobile app",
        "ios app", "ios application", "android app", "android application",
        "iphone app", "ipad app", "app for android", "app for ios",
        "app for iphone", "app for ipad", "smartphone app",
        "smartphone application", "phone app", "tablet app",
        "tablet application", "app for smartphones", "app for tablets",
    ):
        return "mobile_app"

    if has_any("restaurant booking", "restaurant reservation", "table booking",
               "table reservation", "book a table", "reserve a table"):
        return "restaurant_booking"
    if has_any("fitness class", "fitness classes", "class booking",
               "class scheduling", "gym class", "class reservation"):
        return "fitness_booking"
    if has_any("inventory management", "stock management", "warehouse management",
               "inventory tracking", "stock tracking"):
        return "inventory_management"
    if has_any("e commerce", "ecommerce", "online store", "online shop",
               "web shop", "storefront", "online ordering", "online orders", "order online"):
        return "ecommerce"
    if has_any("analytics dashboard", "reporting dashboard", "dashboard",
               "business intelligence dashboard"):
        return "dashboard"
    if has_any("rest api", "restful api", "api development", "backend api",
               "public api", "api service"):
        return "api"
    if has_any("client portal", "customer portal", "vendor portal",
               "employee portal", "member portal"):
        return "portal"
    if has_any("desktop app", "desktop application", "windows application",
               "macos application", "mac application"):
        return "desktop_app"

    if has_any(
        "website", "web site", "webpage", "web page", "web app",
        "web application", "web based application", "web portal",
        "browser based application", "browser based app",
        "browser based platform", "browser application", "landing page",
    ):
        return "website"
    return "general_software"
