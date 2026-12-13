""""Source-contract tests for client/expert session scheduling."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_expert_session_doctype_has_client_expert_and_schedule_fields():
    schema = (ROOT / "egid/professional_services/doctype/expert_session/expert_session.json").read_text()
    for field in ("investor", "service_request", "expert_user", "preferred_start", "preferred_end",
                  "scheduled_start", "scheduled_end", "session_status", "session_mode", "meeting_url"):
        assert f'"fieldname": "{field}"' in schema


def test_investor_session_request_is_bound_to_owned_service_request():
    source = (ROOT / "egid/api/expert_sessions.py").read_text()
    assert 'def request_expert_session(' in source
    assert 'frappe.db.get_value("Professional Service Request", service_request, "investor")' in source
    assert 'owner != investor' in source


def test_provider_can_only_manage_assigned_sessions():
    source = (ROOT / "egid/api/expert_sessions.py").read_text()
    assert 'doc.expert_user == user' in source
    assert 'Only EGID staff or the assigned expert may manage this session.' in source
    assert 'Only EGID staff may assign an expert.' in source


def test_expert_conflicts_are_scoped_to_same_expert():
    source = (ROOT / "egid/api/expert_sessions.py").read_text()
    assert 'WHERE expert_user = %(expert)s' in source
    assert "scheduled_start < %(end)s AND scheduled_end > %(start)s" in source
    assert "This expert already has a confirmed session during that time." in source


def test_expert_session_record_permissions_are_registered():
    hooks = (ROOT / "egid/hooks.py").read_text()
    permissions = (ROOT / "egid/permissions.py").read_text()
    assert '"Expert Session": "egid.permissions.expert_session_query"' in hooks
    assert '"Expert Session": "egid.permissions.has_permission"' in hooks
    assert 'doc.expert_user == user' in permissions
    assert 'def expert_session_query(user=None)' in permissions

def test_expert_assignment_propagates_to_service_request_for_scoped_access():
    source = (ROOT / "egid/api/expert_sessions.py").read_text()
    permissions = (ROOT / "egid/permissions.py").read_text()
    assert 'frappe.db.set_value("Professional Service Request", doc.service_request, "assigned_to", doc.expert_user)' in source
    assert 'doc.assigned_to == user' in permissions
    assert 'assigned_to = " + esc(user)' in permissions

def test_frontend_adapter_exposes_expert_session_api_methods():
    source = (ROOT / "frontend/egid-api-adapter.js").read_text()
    assert "requestExpertSession" in source
    assert "listMyExpertSessions" in source
    assert "manageExpertSession" in source
    assert "egid.api.expert_sessions.request_expert_session" in source


def test_expert_availability_doctype_and_scoped_api_exist():
    schema = (ROOT / "egid/professional_services/doctype/expert_availability/expert_availability.json").read_text()
    api = (ROOT / "egid/api/expert_sessions.py").read_text()
    for field in ("expert_user", "weekday", "start_time", "end_time", "valid_from", "valid_until", "enabled"):
        assert f'"fieldname": "{field}"' in schema
    assert "def get_my_expert_availability(" in api
    assert "def save_expert_availability(" in api
    assert "def delete_expert_availability(" in api
    assert "Experts may manage only their own availability." in api


def test_session_notifications_cover_in_app_and_email():
    api = (ROOT / "egid/api/expert_sessions.py").read_text()
    assert '"doctype": "Notification Log"' in api
    assert "frappe.sendmail(" in api
    assert '_notify_session(doc, "new session requested")' in api
    assert '_notify_session(doc, "updated: " + ", ".join(changed or ["no-op"]))' in api


def test_expert_availability_permissions_are_registered():
    hooks = (ROOT / "egid/hooks.py").read_text()
    permissions = (ROOT / "egid/permissions.py").read_text()
    assert '"Expert Availability": "egid.permissions.expert_availability_query"' in hooks
    assert '"Expert Availability": "egid.permissions.has_permission"' in hooks
    assert 'doc.expert_user == user' in permissions
    assert 'def expert_availability_query(user=None)' in permissions


def test_expert_panel_renders_seven_day_calendar_and_availability_controls():
    source = (ROOT / "frontend/egid-expert-sessions.js").read_text()
    assert "تقويم الجلسات — الأيام السبعة القادمة" in source
    assert "ساعات توافر الخبراء الأسبوعية" in source
    assert "listMyExpertAvailability" in source
    assert "saveExpertAvailability" in source
    assert "deleteExpertAvailability" in source
    assert 'egid:connection-change' not in source


def test_frontend_adapter_keeps_server_reachable_after_permission_error():
    source = (ROOT / "frontend/egid-api-adapter.js").read_text()
    assert "let reachedServer = false;" in source
    assert 'return { source: "backend", data: null, error: state.error };' in source


def test_expert_availability_inputs_are_validated_before_save():
    source = (ROOT / "egid/api/expert_sessions.py").read_text()
    assert "def _validate_availability_slot(values):" in source
    assert "Choose a valid weekday." in source
    assert "Availability end time must be later than start time" in source
    assert "Availability end date cannot be earlier than its start date." in source
    assert "_validate_availability_slot({**current, **values})" in source


def test_frontend_changes_trigger_push_ci():
    workflow = (ROOT / ".github/workflows/frappe-app-check.yml").read_text()
    push = workflow.split("  push:", 1)[1].split("  workflow_dispatch:", 1)[0]
    assert '"frontend/**"' in push


def test_expert_availability_compares_normalized_time_values():
    source = (ROOT / "egid/api/expert_sessions.py").read_text()
    assert "from frappe.utils import get_datetime, get_time, getdate, now_datetime" in source
    assert "if get_time(end) <= get_time(start):" in source


def test_expert_session_and_availability_lifecycle_are_audited_without_private_content():
    source = (ROOT / "egid/api/expert_sessions.py").read_text()
    assert "from egid.audit import record_event" in source
    assert '"Expert Session Requested"' in source
    assert '"Expert Session Updated"' in source
    assert '"Expert Availability Created"' in source
    assert '"Expert Availability Updated"' in source
    assert '"Expert Availability Deleted"' in source
    assert '"status " + current + " -> " + requested' in source
    assert '"expert assignment changed"' in source
    assert '"schedule changed"' in source
    audit_section = source.split('record_event(\n        "Expert Session Requested"', 1)[1].split('_notify_session', 1)[0]
    assert "investor_notes" not in audit_section
    assert "meeting_url" not in audit_section
"