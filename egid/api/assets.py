import frappe

@frappe.whitelist()
def list_published_assets(start=0, page_length=20):
    """List published assets visible to the current user."""
    start = max(int(start), 0)
    page_length = min(max(int(page_length), 1), 100)
    items = frappe.get_list(
        "Industrial Asset",
        filters={"listing_status": "Published"},
        fields=["name", "asset_title", "asset_type", "governorate", "industrial_zone", "area_sqm", "asking_price", "currency"],
        order_by="modified desc", start=start, page_length=page_length,
    )
    return {"items": items, "start": start, "page_length": page_length}
