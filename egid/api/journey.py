import frappe
from frappe.utils import escape_html, now_datetime
from egid.audit import record_event

STAGES = [
    "Registration", "Profile Verification", "Needs Assessment",
    "Opportunity Matching", "Site Selection", "Technical Review",
    "Financial Review", "Legal Review", "Licensing", "Contracting",
    "Implementation", "Operation Readiness", "Completed",
]
STAFF_ROLES = {"EGID Case Officer", "EGID Reviewer", "EGID Manager", "System Manager"}


def _investor_profile():
    user = frappe.session.user
    if not user or user == "Guest" or "EGID Investor" not in set(frappe.get_roles(user)):
        frappe.throw("An authenticated EGID Investor account is required.", frappe.PermissionError)
    profile = frappe.db.get_value("Investor Profile", {"user": user}, "name")
    if not profile:
        frappe.throw("No investor profile is linked to this account.", frappe.PermissionError)
    return profile


@frappe.whitelist()
def get_my_journeys():
    investor = _investor_profile()
    names = frappe.get_all("Investor Journey", filters={"investor": investor}, pluck="name", order_by="modified desc", limit_page_length=20)
    return [frappe.get_doc("Investor Journey", name).as_dict() for name in names]


@frappe.whitelist()
def transition_journey_stage(journey_name, target_stage, notes=None):
    """Staff-only, one-stage-at-a-time transition with a sequential timeline."""
    if frappe.session.user == "Guest":
        frappe.throw("Authentication is required.", frappe.PermissionError)
    if not (set(frappe.get_roles(frappe.session.user)) & STAFF_ROLES):
        frappe.throw("Only authorized EGID staff may advance an investor journey.", frappe.PermissionError)
    if target_stage not in STAGES:
        frappe.throw("Unknown investor journey stage.")
    doc = frappe.get_doc("Investor Journey", journey_name)
    if doc.journey_status in {"Cancelled", "Completed"}:
        frappe.throw("A cancelled or completed journey cannot be advanced.")
    if doc.current_stage not in STAGES:
        frappe.throw("The current journey stage is invalid; staff review is required.")
    current_index = STAGES.index(doc.current_stage)
    target_index = STAGES.index(target_stage)
    if target_index != current_index + 1:
        frappe.throw("Journey stages must advance exactly one step at a time.")
    now = now_datetime()
    if doc.stage_history:
        current_row = doc.stage_history[-1]
        if current_row.stage != doc.current_stage or current_row.stage_status not in {"In Progress", "On Hold"}:
            frappe.throw("Journey timeline is inconsistent; staff review is required.")
        current_row.stage_status = "Completed"
        current_row.completed_on = now
        current_row.updated_by = frappe.session.user
        if notes:
            current_row.notes = escape_html(str(notes)[:2000])
    else:
        doc.append("stage_history", {
            "stage": doc.current_stage,
            "stage_status": "Completed",
            "completed_on": now,
            "updated_by": frappe.session.user,
            "notes": escape_html(str(notes)[:2000]) if notes else None,
        })
    is_final = target_stage == "Completed"
    doc.append("stage_history", {
        "stage": target_stage,
        "stage_status": "Completed" if is_final else "In Progress",
        "started_on": now,
        "completed_on": now if is_final else None,
        "updated_by": frappe.session.user,
    })
    doc.current_stage = target_stage
    doc.journey_status = "Completed" if is_final else "In Progress"
    doc.save(ignore_permissions=True)
    record_event(
        "Investor Journey Stage Advanced",
        "Investor Journey",
        doc.name,
        f"{STAGES[current_index]} -> {target_stage}",
    )
    return doc.as_dict()
