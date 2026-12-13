import frappe
from frappe.model.document import Document
from egid.audit import record_event

ASSET_TRANSITIONS = {
    "Draft": {"Pending Review"},
    "Pending Review": {"Draft", "Approved"},
    "Approved": {"Published"},
    "Published": {"Reserved", "Archived"},
    "Reserved": {"Published", "Closed", "Archived"},
    "Closed": {"Archived"},
    "Archived": set(),
}
STAFF_ROLES = {"EGID Case Officer", "EGID Reviewer", "EGID Manager", "System Manager"}
REVIEW_ROLES = {"EGID Reviewer", "EGID Manager", "System Manager"}
PUBLISH_ROLES = {"EGID Manager", "System Manager"}


class IndustrialAsset(Document):
    def validate(self):
        previous = self.get_doc_before_save()
        if not previous:
            if self.listing_status != "Draft":
                frappe.throw("New industrial assets must start in Draft.")
            return
        changed = self.has_value_changed("listing_status")
        if changed and not frappe.flags.get("egid_asset_transition"):
            frappe.throw("Asset status changes must use the EGID transition action.")
        if changed:
            old_status = previous.listing_status
            new_status = self.listing_status
            if new_status not in ASSET_TRANSITIONS.get(old_status, set()):
                frappe.throw("This industrial asset status transition is not allowed.")
        if self.has_value_changed("owner_investor"):
            frappe.throw("Asset ownership is immutable after creation.")


def transition_asset_status(asset_name, target_status, comment=None):
    """Perform one authorized, audited status transition."""
    user = frappe.session.user
    roles = set(frappe.get_roles(user))
    doc = frappe.get_doc("Industrial Asset", asset_name)
    current = doc.listing_status
    if target_status not in ASSET_TRANSITIONS.get(current, set()):
        frappe.throw("This industrial asset status transition is not allowed.")
    if target_status == "Pending Review":
        own_profile = frappe.db.get_value("Investor Profile", {"user": user}, "name")
        investor_submission = (
            "EGID Investor" in roles and own_profile
            and doc.owner_investor == own_profile and current == "Draft"
        )
        staff_submission = bool(roles & STAFF_ROLES)
        if not (investor_submission or staff_submission):
            frappe.throw("You are not allowed to submit this asset for review.", frappe.PermissionError)
    elif target_status == "Approved":
        if not roles.intersection(REVIEW_ROLES):
            frappe.throw("Only EGID reviewers or managers may approve assets.", frappe.PermissionError)
    elif target_status == "Published":
        if not roles.intersection(PUBLISH_ROLES):
            frappe.throw("Only an EGID manager may publish an asset.", frappe.PermissionError)
    elif target_status in {"Draft", "Archived", "Reserved", "Closed"}:
        if not roles.intersection(STAFF_ROLES):
            frappe.throw("Only authorized EGID staff may perform this transition.", frappe.PermissionError)
    frappe.flags.egid_asset_transition = True
    try:
        doc.listing_status = target_status
        doc.save(ignore_permissions=True)
    finally:
        frappe.flags.egid_asset_transition = False
    if comment:
        doc.add_comment("Comment", text=frappe.utils.escape_html(str(comment)[:2000]))
    record_event(
        "Industrial Asset Status Changed",
        "Industrial Asset",
        doc.name,
        f"{current} -> {target_status}" + (f"; {str(comment)[:500]}" if comment else ""),
    )
    return {"name": doc.name, "listing_status": doc.listing_status}
