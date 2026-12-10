from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_private_asset_api_derives_identity_and_starts_in_draft():
    source = (ROOT / "egid/api/owner_assets.py").read_text(encoding="utf-8")
    assert "frappe.session.user" in source
    assert 'Investor Profile", {"user": user}' in source
    assert '"owner_investor": investor' in source
    assert '"listing_status": "Draft"' in source
    assert 'data.get("owner_investor")' not in source
    assert 'data.get("listing_status")' not in source


def test_public_asset_api_remains_published_only_and_does_not_leak_owner_fields():
    source = (ROOT / "egid/api/assets.py").read_text(encoding="utf-8")
    assert "allow_guest=True" in source
    assert 'filters={"listing_status": "Published"}' in source
    assert "owner_investor" not in source
    assert "internal_notes" not in source


def test_adapter_has_owner_asset_feature_gate_and_csrf():
    source = (ROOT / "frontend/egid-api-adapter.js").read_text(encoding="utf-8")
    assert "listPublishedAssets" in source and "listMyAssets" in source and "createMyAsset" in source
    assert "egid.api.owner_assets.list_my_assets" in source
    assert 'credentials: "include"' in source
    assert "X-Frappe-CSRF-Token" in source
    assert "localStorage" not in source


def test_v4_bridge_never_replaces_demo_catalog_automatically():
    source = (ROOT / "frontend/egid-v4-frappe-bridge.js").read_text(encoding="utf-8")
    assert "listPublishedAssets" in source
    assert "لم يتم استبدال بيانات السوق التجريبية" in source
    assert "textContent" in source
    assert "innerHTML" not in source
