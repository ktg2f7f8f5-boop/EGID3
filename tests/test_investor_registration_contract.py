from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[1]


def test_public_registration_is_pending_only_and_never_accepts_roles_or_passwords():
    source = (ROOT / "egid/api/registration.py").read_text(encoding="utf-8")
    assert '@frappe.whitelist(allow_guest=True)' in source
    assert 'def submit_investor_registration(' in source
    assert '"role"' not in source
    assert '"password"' not in source
    assert '"application_status": "Pending Review"' in source
    assert 'doc.insert(ignore_permissions=True)' in source


def test_registration_doctype_has_no_public_permissions_and_review_fields():
    schema = json.loads((ROOT / "egid/investor_management/doctype/investor_registration_request/investor_registration_request.json").read_text(encoding="utf-8"))
    assert schema["name"] == "Investor Registration Request"
    assert schema["permissions"] == [{"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 0, "report": 1, "export": 0, "print": 1, "email": 0, "share": 0}]
    fields = {field["fieldname"] for field in schema["fields"]}
    assert {"full_name", "email", "phone", "application_status", "reviewed_by", "reviewed_on"} <= fields
