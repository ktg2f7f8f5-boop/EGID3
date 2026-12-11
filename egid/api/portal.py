import frappe
from frappe.utils import now_datetime

INVESTOR_ROLE = "EGID Investor"
PROFILE_FIELDS = [
    "name", "investor_name", "investor_type", "primary_email",
    "primary_phone", "country", "verification_status", "profile_status",
]
JOURNEY_FIELDS = [
    "name", "current_stage", "journey_status", "target_completion_date",
]
BROKERAGE_FIELDS = [
    "name", "industrial_asset", "request_type", "request_status", "requested_at",
]
SERVICE_FIELDS = [
    "name", "service_category", "request_status", "description",
]


def _investor_profile():
    user = frappe.session.user
    if not user or user == "Guest":
        frappe.throw("Authentication is required.", frappe.PermissionError)
    if INVESTOR_ROLE not in set(frappe.get_roles(user)):
        frappe.throw("An EGID Investor account is required.", frappe.PermissionError)
    profile = frappe.db.get_value("Investor Profile", {"user": user}, "name")
    if not profile:
        frappe.throw("No investor profile is linked to this account.", frappe.PermissionError)
    return profile


def _as_dict(value):
    if isinstance(value, str):
        try:
            value = frappe.parse_json(value) or {}
        except Exception:
            frappe.throw("Request body must be valid JSON.")
    if value is None:
        return {}
    if not isinstance(value, dict):
        frappe.throw("Request body must be a JSON object.")
    return value


@frappe.whitelist()
def get_my_portal():
    """Return only the authenticated investor's own profile, journey and requests."""
    investor = _investor_profile()
    profile = frappe.db.get_value(
        "Investor Profile", investor, PROFILE_FIELDS, as_dict=True
    )
    journeys = frappe.get_all(
        "Investor Journey",
        filters={"investor": investor},
        fields=JOURNEY_FIELDS,
        order_by="modified desc",
        limit_page_length=10,
    )
    brokerage = frappe.get_all(
        "Brokerage Request",
        filters={"investor": investor},
        fields=BROKERAGE_FIELDS,
        order_by="modified desc",
        limit_page_length=20,
    )
    services = frappe.get_all(
        "Professional Service Request",
        filters={"investor": investor},
        fields=SERVICE_FIELDS,
        order_by="modified desc",
        limit_page_length=20,
    )
    return {
        "investor": profile,
        "journeys": journeys,
        "brokerage_requests": brokerage,
        "service_requests": services,
    }


@frappe.whitelist()
def create_brokerage_request(payload=None):
    """Create a brokerage request for the session investor; never accepts investor identity."""
    investor = _investor_profile()
    data = _as_dict(payload)
    asset = (data.get("industrial_asset") or "").strip()
    request_type = (data.get("request_type") or "").strip()
    if not asset:
        frappe.throw("industrial_asset is required.")
    if request_type not in {"Buy", "Lease", "Sell", "Other"}:
        frappe.throw("Unsupported brokerage request type.")
    asset_status = frappe.db.get_value("Industrial Asset", asset, "listing_status")
    if asset_status != "Published":
        frappe.throw("Only published industrial assets can receive public brokerage requests.")
    doc = frappe.get_doc({
        "doctype": "Brokerage Request",
        "investor": investor,
        "industrial_asset": asset,
        "request_type": request_type,
        "request_status": "Submitted",
        "requested_at": now_datetime(),
    })
    doc.insert(ignore_permissions=True)
    return {"name": doc.name, "request_status": doc.request_status}


@frappe.whitelist()
def create_professional_service_request(payload=None):
    """Create a service request for the session investor using the DocType's declared options."""
    investor = _investor_profile()
    data = _as_dict(payload)
    raw_category = data.get("service_category") or ""
    raw_description = data.get("description") or ""
    if not isinstance(raw_category, str) or not isinstance(raw_description, str):
        frappe.throw("Service category and description must be text values.")
    category = raw_category.strip()
    description = raw_description.strip()
    allowed = {
        "Legal", "Engineering", "Financial", "Licensing",
        "Technical", "Feasibility Study", "Other",
    }
    if category not in allowed:
        frappe.throw("Unsupported professional service category.")
    if len(description) > 5000:
        frappe.throw("Description exceeds the 5000 character limit.")
    doc = frappe.get_doc({
        "doctype": "Professional Service Request",
        "investor": investor,
        "service_category": category,
        "request_status": "Submitted",
        "description": description,
    })
    doc.insert(ignore_permissions=True)
    return {"name": doc.name, "request_status": doc.request_status}
