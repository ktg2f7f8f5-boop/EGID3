import frappe

PUBLIC_ASSET_FIELDS = [
    "name", "asset_title", "asset_type", "governorate",
    "industrial_zone", "area_sqm", "asking_price", "currency",
]
OWNER_ASSET_FIELDS = PUBLIC_ASSET_FIELDS + ["listing_status", "modified"]
ASSET_TYPES = {"Industrial Land", "Factory", "Warehouse", "Industrial Unit", "Other"}


def _investor_profile():
    user = frappe.session.user
    if not user or user == "Guest":
        frappe.throw("Authentication is required.", frappe.PermissionError)
    if "EGID Investor" not in set(frappe.get_roles(user)):
        frappe.throw("An EGID Investor account is required.", frappe.PermissionError)
    profile = frappe.db.get_value("Investor Profile", {"user": user}, "name")
    if not profile:
        frappe.throw("No investor profile is linked to this account.", frappe.PermissionError)
    return profile


def _payload(value):
    if isinstance(value, str):
        try:
            value = frappe.parse_json(value) or {}
        except Exception:
            frappe.throw("Request body must be valid JSON.")
    if not isinstance(value, dict):
        frappe.throw("Asset payload must be an object.")
    return value


@frappe.whitelist(allow_guest=True)
def list_published_assets(start=0, page_length=20):
    """Public catalog: published records only and an explicit public-field allowlist."""
    try:
        start = max(int(start), 0)
        page_length = min(max(int(page_length), 1), 100)
    except (TypeError, ValueError):
        frappe.throw("Pagination values must be integers.")
    items = frappe.get_all(
        "Industrial Asset",
        filters={"listing_status": "Published"},
        fields=PUBLIC_ASSET_FIELDS,
        order_by="modified desc",
        start=start,
        page_length=page_length,
    )
    return {"items": items, "start": start, "page_length": page_length}


@frappe.whitelist()
def list_my_assets(start=0, page_length=20):
    """Private owner catalog; never accepts an investor/profile identifier."""
    investor = _investor_profile()
    try:
        start = max(int(start), 0)
        page_length = min(max(int(page_length), 1), 100)
    except (TypeError, ValueError):
        frappe.throw("Pagination values must be integers.")
    items = frappe.get_all(
        "Industrial Asset",
        filters={"owner_investor": investor},
        fields=OWNER_ASSET_FIELDS,
        order_by="modified desc",
        start=start,
        page_length=page_length,
    )
    return {"items": items, "start": start, "page_length": page_length}


@frappe.whitelist()
def create_my_asset(payload=None):
    """Create an investor-owned Draft asset. Status and owner are server-controlled."""
    investor = _investor_profile()
    data = _payload(payload)
    title = (data.get("asset_title") or "").strip()
    asset_type = (data.get("asset_type") or "").strip()
    if not title or len(title) > 180:
        frappe.throw("asset_title is required and must not exceed 180 characters.")
    if asset_type not in ASSET_TYPES:
        frappe.throw("Unsupported industrial asset type.")
    doc_data = {
        "doctype": "Industrial Asset",
        "asset_title": title,
        "asset_type": asset_type,
        "owner_investor": investor,
        "listing_status": "Draft",
    }
    for field in ("governorate", "industrial_zone"):
        value = (data.get(field) or "").strip()
        if len(value) > 140:
            frappe.throw(field + " exceeds the maximum length.")
        doc_data[field] = value or None
    if data.get("area_sqm") not in (None, ""):
        try:
            area = float(data["area_sqm"])
        except (TypeError, ValueError):
            frappe.throw("area_sqm must be numeric.")
        if area <= 0 or area > 100000000:
            frappe.throw("area_sqm is outside the accepted range.")
        doc_data["area_sqm"] = area
    if data.get("asking_price") not in (None, ""):
        try:
            price = float(data["asking_price"])
        except (TypeError, ValueError):
            frappe.throw("asking_price must be numeric.")
        if price < 0:
            frappe.throw("asking_price cannot be negative.")
        doc_data["asking_price"] = price
    currency = (data.get("currency") or "").strip()
    if currency:
        if not frappe.db.exists("Currency", currency):
            frappe.throw("Unknown currency.")
        doc_data["currency"] = currency
    doc = frappe.get_doc(doc_data)
    doc.insert(ignore_permissions=True)
    return {"name": doc.name, "listing_status": doc.listing_status}
