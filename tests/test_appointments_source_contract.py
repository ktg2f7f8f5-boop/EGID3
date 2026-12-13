"""Source-contract regression checks for the Investor Appointment module.

These checks validate repository consistency only. They do not replace Frappe
runtime, database, permission, or API integration tests on a disposable site.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCTYPE_DIR = ROOT / "egid/investor_management/doctype/investor_appointment"


def _doctype():
    return json.loads((DOCTYPE_DIR / "investor_appointment.json").read_text(encoding="utf-8"))


def test_appointment_doctype_matches_api_contract():
    schema = _doctype()
    assert schema["name"] == "Investor Appointment"
    fields = {field["fieldname"]: field for field in schema["fields"]}
    required = {
        "investor", "journey", "appointment_type", "preferred_start",
        "preferred_end", "appointment_status", "confirmed_start",
        "confirmed_end", "location", "meeting_url", "requested_at",
        "investor_notes",
    }
    assert required <= set(fields)
    assert fields["investor"]["options"] == "Investor Profile"
    assert fields["journey"]["options"] == "Investor Journey"
    assert fields["appointment_status"]["default"] == "Requested"
    assert set(schema["permissions"][0]) >= {"role", "read"}
    assert any(p["role"] == "EGID Investor" and p.get("read") == 1 for p in schema["permissions"])


def test_appointment_api_derives_investor_from_session_and_limits_staff_actions():
    source = (ROOT / "egid/api/appointments.py").read_text(encoding="utf-8")
    assert 'user = frappe.session.user' in source
    assert 'frappe.db.get_value("Investor Profile", {"user": user}, "name")' in source
    assert '"investor": investor' in source
    assert 'data.get("investor")' not in source
    assert 'def update_appointment(' in source
    assert '_staff_user()' in source
    assert 'doc.check_permission("write")' in source


def test_appointment_api_enforces_ranges_transitions_and_conflicts():
    source = (ROOT / "egid/api/appointments.py").read_text(encoding="utf-8")
    for token in (
        '"Requested": {"Confirmed", "Cancelled"}',
        '"Confirmed": {"Rescheduled", "Cancelled", "Completed"}',
        '"Rescheduled": {"Confirmed", "Cancelled", "Completed"}',
        '_validate_range(preferred_start, preferred_end, "Preferred")',
        '_validate_no_conflict(start, end, exclude=doc.name)',
        'next_status not in TRANSITIONS.get(current, set())',
    ):
        assert token in source


def test_appointment_permissions_are_registered_for_list_and_document_access():
    hooks = (ROOT / "egid/hooks.py").read_text(encoding="utf-8")
    permissions = (ROOT / "egid/permissions.py").read_text(encoding="utf-8")
    assert '"Investor Appointment": "egid.permissions.investor_appointment_query"' in hooks
    assert '"Investor Appointment": "egid.permissions.has_permission"' in hooks
    assert 'if doc.doctype == "Investor Appointment":' in permissions
    assert 'return "investor = " + esc(own) if own else "1=0"' in permissions


def test_appointment_requests_and_staff_updates_are_audited_without_private_notes():
    source = (ROOT / "egid/api/appointments.py").read_text(encoding="utf-8")
    assert "from egid.audit import record_event" in source
    assert '"Investor Appointment Requested"' in source
    assert '"Investor Appointment Updated"' in source
    assert 'changed.append("confirmed schedule changed")' in source
    assert 'changed.append("location updated")' in source
    assert 'changed.append("meeting URL updated")' in source
    # Audit payloads deliberately exclude investor notes, meeting URLs, and raw form data.
    assert 'record_event("Investor Appointment Updated", "Investor Appointment", doc.name, "; ".join(changed))' in source
