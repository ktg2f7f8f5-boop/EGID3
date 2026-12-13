import frappe
from frappe.utils import now_datetime

from egid.audit import record_event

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
    "name", "service_code", "service_title", "service_category", "request_status", "description",
]

SERVICE_CATALOG = [
    {"id": "SRV-1", "title_ar": "التراخيص والموافقات الحكومية", "title_en": "Gov Licenses & Approvals", "cat": "legal_lic"},
    {"id": "SRV-2", "title_ar": "التسويق والمبيعات", "title_en": "Marketing & Sales", "cat": "fin_ops"},
    {"id": "SRV-3", "title_ar": "الموارد البشرية", "title_en": "Human Resources", "cat": "intl_hr"},
    {"id": "SRV-4", "title_ar": "الخدمات القانونية", "title_en": "Legal Services", "cat": "legal_lic"},
    {"id": "SRV-5", "title_ar": "المحاسبة والضرائب والتمويل", "title_en": "Accounting, Tax & Finance", "cat": "fin_ops"},
    {"id": "SRV-6", "title_ar": "المشتريات والتوريدات", "title_en": "Procurement & Supply", "cat": "fin_ops"},
    {"id": "SRV-7", "title_ar": "الإنشاءات والمقاولات", "title_en": "Construction & Contracting", "cat": "real_eng"},
    {"id": "SRV-8", "title_ar": "الهندسة والتصميم", "title_en": "Engineering & Design", "cat": "real_eng"},
    {"id": "SRV-9", "title_ar": "النقل واللوجستيات", "title_en": "Transport & Logistics", "cat": "fin_ops"},
    {"id": "SRV-10", "title_ar": "الصناعات الوسيطة والتصنيع لدى الغير", "title_en": "Contract Manufacturing", "cat": "fin_ops"},
    {"id": "SRV-11", "title_ar": "الاستشارات ودراسات الجدوى", "title_en": "Advisory & Feasibility", "cat": "real_eng"},
    {"id": "SRV-12", "title_ar": "الترجمة وخدمات المستثمر الأجنبي", "title_en": "Translation & Foreign Investor", "cat": "intl_hr"},
    {"id": "SRV-13", "title_ar": "الإسكان والخدمات المساندة", "title_en": "Housing & Support Services", "cat": "intl_hr"},
]

SERVICE_STATUS_TRANSITIONS = {
    "Submitted": {"Under Review", "Rejected", "Cancelled"},
    "Under Review": {"In Progress", "Awaiting Investor", "Rejected", "Cancelled"},
    "Awaiting Investor": {"Under Review", "In Progress", "Cancelled"},
    "In Progress": {"Awaiting Investor", "Completed", "Rejected", "Cancelled"},
    "Completed": set(), "Rejected": set(), "Cancelled": set(),
}
SERVICE_STAFF_ROLES = {"EGID Case Officer", "EGID Reviewer", "EGID Manager", "System Manager"}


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
    service_code = data.get("service_code") or ""
    if not isinstance(service_code, str):
        frappe.throw("service_code must be a text value.")
    service_code = service_code.strip()
    catalog_item = next((item for item in SERVICE_CATALOG if item["id"] == service_code), None) if service_code else None
    legacy_allowed = {"Legal", "Engineering", "Financial", "Licensing", "Technical", "Feasibility Study", "Other"}
    if service_code and not catalog_item:
        frappe.throw("Unsupported professional service code.")
    if not service_code and category not in legacy_allowed:
        frappe.throw("Unsupported professional service category.")
    if service_code and category:
        frappe.throw("Send service_code or legacy service_category, not both.")
    if len(description) > 5000:
        frappe.throw("Description exceeds the 5000 character limit.")
    doc = frappe.get_doc({
        "doctype": "Professional Service Request",
        "investor": investor,
        "service_code": service_code or None,
        "service_title": catalog_item["title_ar"] if catalog_item else None,
        "service_category": category or None,
        "request_status": "Submitted",
        "description": description,
    })
    doc.insert(ignore_permissions=True)
    record_event("Professional Service Request Created", "Professional Service Request", doc.name, "service=" + (service_code or category or "unspecified"))
    result = {"name": doc.name, "request_status": doc.request_status}
    if catalog_item:
        result.update({"service_code": service_code, "service_title": catalog_item["title_ar"]})
    return result


@frappe.whitelist()
def get_professional_service_catalog():
    """Return the canonical, server-owned V4 service catalog."""
    return SERVICE_CATALOG


def _service_staff():
    user = frappe.session.user
    if not user or user == "Guest":
        frappe.throw("Authentication is required.", frappe.PermissionError)
    if not set(frappe.get_roles(user)).intersection(SERVICE_STAFF_ROLES):
        frappe.throw("Staff permission is required to manage service requests.", frappe.PermissionError)


@frappe.whitelist()
def transition_professional_service_request(name, target_status, comment=None):
    """Apply an allowed service-request status transition for authorized staff."""
    _service_staff()
    if not isinstance(name, str) or not name.strip():
        frappe.throw("Request name is required.")
    if not isinstance(target_status, str) or target_status not in SERVICE_STATUS_TRANSITIONS:
        frappe.throw("Unsupported professional service status.")
    doc = frappe.get_doc("Professional Service Request", name)
    if target_status not in SERVICE_STATUS_TRANSITIONS.get(doc.request_status, set()):
        frappe.throw("This professional service status transition is not allowed.")
    current_status = doc.request_status
    if comment is not None and not isinstance(comment, str):
        frappe.throw("Workflow comment must be text.")
    doc.request_status = target_status
    doc.save(ignore_permissions=True)
    record_event("Professional Service Request Status Changed", "Professional Service Request", doc.name, current_status + " -> " + target_status)
    if comment and comment.strip() and hasattr(doc, "add_comment"):
        doc.add_comment("Comment", comment.strip()[:2000])
    return {"name": doc.name, "request_status": doc.request_status}


@frappe.whitelist()
def assign_professional_service_request(name, assigned_to):
    """Assign a request to an EGID Service Provider; staff-only action."""
    _service_staff()
    if not isinstance(name, str) or not name.strip() or not isinstance(assigned_to, str) or not assigned_to.strip():
        frappe.throw("Request name and assignee are required.")
    if not frappe.db.get_value("User", assigned_to, "name"):
        frappe.throw("The selected user does not exist.")
    if "EGID Service Provider" not in set(frappe.get_roles(assigned_to)):
        frappe.throw("The selected user must have the EGID Service Provider role.")
    name = name.strip()
    assigned_to = assigned_to.strip()
    doc = frappe.get_doc("Professional Service Request", name)
    previous_assignee = doc.assigned_to
    if previous_assignee == assigned_to:
        return {"name": doc.name, "assigned_to": doc.assigned_to}
    doc.assigned_to = assigned_to
    doc.save(ignore_permissions=True)
    record_event("Professional Service Request Assigned", "Professional Service Request", doc.name, (previous_assignee or "unassigned") + " -> " + assigned_to)
    if hasattr(doc, "add_comment"):
        doc.add_comment("Comment", "Assigned to " + assigned_to)
    return {"name": doc.name, "assigned_to": doc.assigned_to}
