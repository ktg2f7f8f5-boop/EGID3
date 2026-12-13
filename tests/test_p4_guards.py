from pathlib import Path
import ast
import json


def test_python_sources_parse():
    for path in Path("egid").rglob("*.py"):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def test_doctype_json_is_valid():
    for path in Path("egid").rglob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))


def test_public_asset_api_is_allowlisted_and_published_only():
    source = Path("egid/api/assets.py").read_text(encoding="utf-8")
    assert '@frappe.whitelist(allow_guest=True)' in source
    assert 'filters={"listing_status": "Published"}' in source
    assert "PUBLIC_ASSET_FIELDS" in source
    assert "owner_investor" not in source


def test_asset_status_transition_is_server_gated():
    source = Path("egid/industrial_marketplace/doctype/industrial_asset/industrial_asset.py").read_text(encoding="utf-8")
    assert 'target_status == "Approved"' in source
    assert 'target_status == "Published"' in source
    assert "frappe.flags.egid_asset_transition = True" in source
    assert "doc.save(ignore_permissions=True)" in source


def test_published_asset_can_be_reserved_and_reservation_can_be_released():
    source = Path("egid/industrial_marketplace/doctype/industrial_asset/industrial_asset.py").read_text(encoding="utf-8")
    assert '"Published": {"Reserved", "Archived"}' in source
    assert '"Reserved": {"Published", "Closed", "Archived"}' in source
    assert 'target_status in {"Draft", "Archived", "Reserved", "Closed"}' in source


def test_asset_status_transitions_are_audited_and_system_manager_can_administer():
    source = Path("egid/industrial_marketplace/doctype/industrial_asset/industrial_asset.py").read_text()
    assert "from egid.audit import record_event" in source
    assert '"Industrial Asset Status Changed"' in source
    assert '"System Manager"' in source.split("STAFF_ROLES =", 1)[1].split("\n", 1)[0]
    assert '"System Manager"' in source.split("REVIEW_ROLES =", 1)[1].split("\n", 1)[0]
    assert '"System Manager"' in source.split("PUBLISH_ROLES =", 1)[1].split("\n", 1)[0]
