import frappe


@frappe.whitelist(allow_guest=True)
def ping():
    """Minimal public liveness probe; exposes no infrastructure details."""
    return {"ok": True, "app": "egid", "version": frappe.get_attr("egid.__version__")}
