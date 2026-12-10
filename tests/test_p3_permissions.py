from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import ModuleType, SimpleNamespace
import sys


ROOT = Path(__file__).resolve().parents[1]


def _load_permissions(monkeypatch, roles, own_profile=None):
    fake_frappe = ModuleType("frappe")
    fake_frappe.session = SimpleNamespace(user="test-user")
    fake_frappe.get_roles = lambda user: list(roles)
    fake_frappe.db = SimpleNamespace(
        get_value=lambda *args, **kwargs: own_profile,
        escape=lambda value: "'" + str(value).replace("'", "''") + "'",
    )
    monkeypatch.setitem(sys.modules, "frappe", fake_frappe)

    spec = spec_from_file_location(
        "egid_permissions_under_test", ROOT / "egid" / "permissions.py"
    )
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_service_provider_can_read_only_assigned_service_requests(monkeypatch):
    permissions = _load_permissions(
        monkeypatch, {"EGID Service Provider"}, own_profile=None
    )
    assigned_request = SimpleNamespace(
        doctype="Professional Service Request",
        investor="INVESTOR-A",
        assigned_to="test-user",
    )
    unassigned_request = SimpleNamespace(
        doctype="Professional Service Request",
        investor="INVESTOR-B",
        assigned_to="another-user",
    )

    assert permissions.has_permission(
        assigned_request, user="test-user", permission_type="read"
    ) is True
    assert permissions.has_permission(
        unassigned_request, user="test-user", permission_type="read"
    ) is False
    assert permissions.professional_service_request_query(user="test-user") == (
        "(assigned_to = 'test-user')"
    )


def test_investor_can_read_only_own_service_requests(monkeypatch):
    permissions = _load_permissions(
        monkeypatch, {"EGID Investor"}, own_profile="INVESTOR-A"
    )
    own_request = SimpleNamespace(
        doctype="Professional Service Request",
        investor="INVESTOR-A",
        assigned_to=None,
    )
    other_request = SimpleNamespace(
        doctype="Professional Service Request",
        investor="INVESTOR-B",
        assigned_to="test-user",
    )

    assert permissions.has_permission(
        own_request, user="test-user", permission_type="read"
    ) is True
    assert permissions.has_permission(
        other_request, user="test-user", permission_type="read"
    ) is False
    query = permissions.professional_service_request_query(user="test-user")
    assert query == "(investor = 'INVESTOR-A')"
    assert "assigned_to" not in query


def test_unmapped_user_with_unknown_role_fails_closed(monkeypatch):
    permissions = _load_permissions(
        monkeypatch, {"Unrecognized EGID Role"}, own_profile=None
    )
    request = SimpleNamespace(
        doctype="Professional Service Request",
        investor="INVESTOR-A",
        assigned_to="test-user",
    )

    assert permissions.has_permission(
        request, user="test-user", permission_type="read"
    ) is False
    assert permissions.professional_service_request_query(user="test-user") == "1=0"
