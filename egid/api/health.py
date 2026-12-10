import frappe

@frappe.whitelist()
def ping():
    """Authenticated health check; exposes no infrastructure details."""
    return {"ok": True, "app": "egid", "version": frappe.get_attr("egid.__version__")}
