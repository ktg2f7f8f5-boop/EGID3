"""Source-contract tests for the appointment API; full permission and DB behavior needs a Frappe site."""
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_appointment_doctype_contract():
    schema = (ROOT / "egid/investor_management/doctype/investor_appointment/investor_appointment.json").read_text()
    for field in ("investor", "journey", "appointment_type", "preferred_start", "preferred_end", "appointment_status", "confirmed_start", "confirmed_end", "requested_at"):
        assert f'"fieldname": "{field}"' in schema


def test_investor_api_is_session_bound_and_journey_scoped():
    source = (ROOT / "egid/api/appointments.py").read_text()
    assert 'frappe.session.user' in source
    assert 'frappe.db.get_value("Investor Profile", {"user": user}, "name")' in source
    assert 'frappe.db.get_value("Investor Journey", journey, "investor") != investor' in source
    assert 'filters={"investor": investor}' in source


def test_staff_lifecycle_is_role_gated_and_transition_limited():
    source = (ROOT / "egid/api/appointments.py").read_text()
    assert 'STAFF_ROLES = {"EGID Case Officer", "EGID Reviewer", "EGID Manager", "System Manager"}' in source
    assert 'doc.check_permission("write")' in source
    assert 'TRANSITIONS = {' in source
    assert 'def update_appointment(' in source


def test_confirmed_appointments_reject_overlapping_time_ranges():
    source = (ROOT / "egid/api/appointments.py").read_text()
    assert "confirmed_start < %(end)s" in source
    assert "confirmed_end > %(start)s" in source
    assert "appointment_status IN ('Confirmed', 'Rescheduled')" in source
    assert "This time conflicts with another confirmed appointment." in source


def test_meeting_url_requires_http_scheme_and_host():
    source = (ROOT / "egid/api/appointments.py").read_text()
    assert 'parsed.scheme not in {"https", "http"}' in source
    assert "not parsed.netloc" in source


def test_datetime_validation_rejects_partial_and_reversed_ranges():
    source = (ROOT / "egid/investor_management/doctype/investor_appointment/investor_appointment.py").read_text()
    assert "if bool(start) != bool(end)" in source
    assert "get_datetime(end) <= get_datetime(start)" in source
