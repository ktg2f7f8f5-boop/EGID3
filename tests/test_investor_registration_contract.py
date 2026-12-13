from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[1]


def test_public_registration_is_pending_only_and_never_accepts_roles_or_passwords():
    source = (ROOT / "egid/api/registration.py").read_text(encoding="utf-8")
    public = source.split("def review_investor_registration", 1)[0]
    assert '@frappe.whitelist(allow_guest=True)' in public
    assert 'def submit_investor_registration(' in public
    assert '"role"' not in public
    assert '"password"' not in public
    assert '"application_status": "Pending Review"' in public
    assert 'doc.insert(ignore_permissions=True)' in public


def test_registration_review_provisions_only_investor_role_after_staff_approval():
    source = (ROOT / "egid/api/registration.py").read_text(encoding="utf-8")
    review = source.split("def review_investor_registration", 1)[1]
    assert "EGID Reviewer" in review and "EGID Manager" in review
    assert '"roles": [{"role": "EGID Investor"}]' in review
    assert '"doctype": "Investor Profile"' in review
    assert '"application_status": "Pending Review"' not in review
    assert "send_welcome_email" in review
    assert 'request.application_status = "Approved"' in review


def test_registration_doctype_has_restricted_review_permissions_and_fields():
    schema = json.loads((ROOT / "egid/investor_management/doctype/investor_registration_request/investor_registration_request.json").read_text(encoding="utf-8"))
    assert schema["name"] == "Investor Registration Request"
    roles = {permission["role"] for permission in schema["permissions"]}
    assert roles == {"EGID Reviewer", "EGID Manager", "System Manager"}
    fields = {field["fieldname"] for field in schema["fields"]}
    assert {"full_name", "email", "phone", "application_status", "reviewed_by", "reviewed_on"} <= fields
