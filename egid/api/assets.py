import frappe

PUBLIC_ASSET_FIELDS = [
    "name", "asset_title", "asset_type", "governorate",
    "industrial_zone", "area_sqm", "asking_price", "currency",
]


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
