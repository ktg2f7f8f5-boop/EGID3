import frappe
from egid.industrial_marketplace.doctype.industrial_asset.industrial_asset import transition_asset_status


@frappe.whitelist()
def transition_asset(asset_name, target_status, comment=None):
    """Authenticated workflow action; permissions are checked in the domain service."""
    if frappe.session.user == "Guest":
        frappe.throw("Authentication is required.", frappe.PermissionError)
    return transition_asset_status(asset_name, target_status, comment)
