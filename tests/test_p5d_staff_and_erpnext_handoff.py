from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]


def test_audit_and_handoff_doctypes_are_present():
    audit = json.loads((ROOT / "egid/investor_management/doctype/egid_audit_event/egid_audit_event.json").read_text())
    handoff = json.loads((ROOT / "egid/investor_management/doctype/egid_finance_handoff/egid_finance_handoff.json").read_text())
    assert audit["permissions"] == [{"role":"System Manager","read":1,"report":1,"export":1}]
    assert any(f["fieldname"] == "erpnext_reference_name" for f in handoff["fields"])


def test_staff_dashboard_is_role_gated_and_aggregate_only():
    source = (ROOT / "egid/api/staff_dashboard.py").read_text()
    assert "STAFF_ROLES" in source and "frappe.db.count" in source
    assert "_require_staff(manager_only=True)" in source


def test_finance_handoff_requires_terminal_status_and_creates_no_finance_document():
    source = (ROOT / "egid/api/finance_handoff.py").read_text()
    assert '"Brokerage Request": ("request_status", "Won")' in source
    assert '"Professional Service Request": ("request_status", "Completed")' in source
    assert '"handoff_status": "Pending Review"' in source
    assert "Sales Invoice" not in source and "Journal Entry" not in source and "Payment Entry" not in source


def test_audit_helper_is_server_stamped():
    source = (ROOT / "egid/audit.py").read_text()
    assert "frappe.session.user" in source and "now_datetime()" in source
    assert "insert(ignore_permissions=True)" in source


def test_new_doctypes_are_protected():
    hooks = (ROOT / "egid/hooks.py").read_text()
    permissions = (ROOT / "egid/permissions.py").read_text()
    for name in ("EGID Audit Event", "EGID Finance Handoff"):
        assert f'"{name}"' in hooks and f'"{name}"' in permissions
