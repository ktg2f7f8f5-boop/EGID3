from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]


def test_investor_appointment_doctype_matches_api_contract():
    path = ROOT / "egid/investor_management/doctype/investor_appointment/investor_appointment.json"
    doctype = json.loads(path.read_text(encoding="utf-8"))
    fields = {field["fieldname"]: field for field in doctype["fields"]}
    required = {
        "investor", "journey", "appointment_type", "preferred_start", "preferred_end",
        "appointment_status", "confirmed_start", "confirmed_end", "location",
        "meeting_url", "requested_at", "investor_notes",
    }
    assert required <= set(fields)
    assert fields["appointment_status"]["options"].splitlines() == [
        "Requested", "Confirmed", "Rescheduled", "Cancelled", "Completed"
    ]
    assert {p["role"] for p in doctype["permissions"]} >= {
        "EGID Investor", "EGID Case Officer", "EGID Reviewer", "EGID Manager", "System Manager"
    }


def test_appointment_api_uses_session_identity_and_owns_journey():
    source = (ROOT / "egid/api/appointments.py").read_text(encoding="utf-8")
    assert 'frappe.session.user' in source
    assert 'frappe.db.get_value("Investor Profile", {"user": user}, "name")' in source
    assert 'frappe.db.get_value("Investor Journey", journey, "investor") != investor' in source
    assert '"appointment_status": "Requested"' in source


def test_appointment_doctype_validates_both_datetime_ranges():
    source = (ROOT / "egid/investor_management/doctype/investor_appointment/investor_appointment.py").read_text(encoding="utf-8")
    assert 'self._validate_range("preferred_start", "preferred_end", "Preferred")' in source
    assert 'self._validate_range("confirmed_start", "confirmed_end", "Confirmed")' in source
    assert 'get_datetime(end) <= get_datetime(start)' in source
