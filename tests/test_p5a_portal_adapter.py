from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_portal_api_uses_session_identity_and_fixed_fields():
    source = (ROOT / "egid/api/portal.py").read_text(encoding="utf-8")
    assert 'frappe.session.user' in source
    assert 'Investor Profile", {"user": user}' in source
    assert 'data.get("investor")' not in source
    assert '"internal_notes"' not in source
    assert '"assigned_broker"' not in source


def test_brokerage_creation_requires_published_asset_and_server_status():
    source = (ROOT / "egid/api/portal.py").read_text(encoding="utf-8")
    assert 'asset_status != "Published"' in source
    assert '"request_status": "Submitted"' in source
    assert '"investor": investor' in source


def test_service_request_uses_declared_categories_and_no_finance_side_effects():
    source = (ROOT / "egid/api/portal.py").read_text(encoding="utf-8")
    for category in ("Legal", "Engineering", "Financial", "Licensing", "Technical", "Feasibility Study", "Other"):
        assert f'"{category}"' in source
    assert "Sales Invoice" not in source
    assert "Journal Entry" not in source
    assert "Payment Entry" not in source


def test_frontend_adapter_is_opt_in_and_has_demo_fallback():
    source = (ROOT / "frontend/egid-api-adapter.js").read_text(encoding="utf-8")
    assert "backend: false" in source
    assert 'credentials: "include"' in source
    assert 'X-Frappe-CSRF-Token' in source
    assert 'mode: "demo"' in source
    assert "localStorage" not in source
    assert "apiBaseUrl" in source
