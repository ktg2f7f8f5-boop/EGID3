"""Behavioral tests for the authenticated investor service-request endpoint."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import ModuleType, SimpleNamespace
import sys


ROOT = Path(__file__).resolve().parents[1]


def _load_portal(monkeypatch, roles, profile="INV-001"):
    fake_frappe = ModuleType("frappe")
    fake_frappe.session = SimpleNamespace(user="investor@example.test")
    fake_frappe.PermissionError = type("FrappePermissionError", (Exception,), {})
    fake_frappe.whitelist = lambda *args, **kwargs: (lambda fn: fn)
    fake_frappe.get_roles = lambda user: list(roles)
    fake_frappe.db = SimpleNamespace(get_value=lambda *args, **kwargs: profile)
    fake_frappe.parse_json = lambda value: __import__("json").loads(value)
    fake_frappe.throw = lambda message, exc=None: (_ for _ in ()).throw(
        (exc or Exception)(message)
    )
    created = {}

    class FakeDoc:
        name = "SRV-00001"
        request_status = "Submitted"

        def __init__(self, values):
            self.values = values

        def insert(self, **kwargs):
            created["insert_kwargs"] = kwargs
            created["values"] = self.values

    fake_frappe.get_doc = lambda values: FakeDoc(values)
    fake_utils = ModuleType("frappe.utils")
    fake_utils.now_datetime = lambda: "2026-12-11 10:00:00"
    monkeypatch.setitem(sys.modules, "frappe", fake_frappe)
    monkeypatch.setitem(sys.modules, "frappe.utils", fake_utils)

    spec = spec_from_file_location(
        "egid_portal_under_test", ROOT / "egid" / "api" / "portal.py"
    )
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, created


def test_investor_service_request_uses_guarded_server_creation(monkeypatch):
    portal, created = _load_portal(monkeypatch, {"EGID Investor"})
    result = portal.create_professional_service_request({
        "service_category": "Engineering",
        "description": "Review the preliminary industrial layout.",
        "investor": "INV-OTHER",
        "request_status": "Completed",
    })

    assert result == {"name": "SRV-00001", "request_status": "Submitted"}
    assert created["insert_kwargs"] == {"ignore_permissions": True}
    assert created["values"]["investor"] == "INV-001"
    assert created["values"]["request_status"] == "Submitted"
    assert created["values"]["service_category"] == "Engineering"


def test_non_investor_cannot_use_service_request_creation(monkeypatch):
    portal, created = _load_portal(monkeypatch, {"EGID Service Provider"})
    try:
        portal.create_professional_service_request({
            "service_category": "Engineering"
        })
    except Exception as exc:
        assert "EGID Investor" in str(exc)
    else:
        raise AssertionError("A service provider must not create investor requests.")
    assert created == {}


def test_invalid_service_category_is_rejected_before_insert(monkeypatch):
    portal, created = _load_portal(monkeypatch, {"EGID Investor"})
    try:
        portal.create_professional_service_request({
            "service_category": "Unapproved category"
        })
    except Exception as exc:
        assert "Unsupported professional service category" in str(exc)
    else:
        raise AssertionError("An unsupported service category must be rejected.")
    assert created == {}



def test_professional_service_panel_is_connected_to_v4_bridge():
    adapter = (ROOT / "frontend/egid-api-adapter.js").read_text()
    bridge = (ROOT / "frontend/egid-v4-frappe-bridge.js").read_text()
    panel = (ROOT / "frontend/egid-professional-services.js").read_text()
    assert "createProfessionalServiceRequest" in adapter
    assert "listMyProfessionalServiceRequests" in adapter
    assert "egid.api.portal.create_professional_service_request" in adapter
    assert "loadProfessionalServices();" in bridge
    assert 'getElementById("page-services")' in panel
    assert "EGIDApi.createProfessionalServiceRequest" in panel
    assert "EGIDApi.listMyProfessionalServiceRequests" in panel


def test_non_object_service_payload_is_rejected(monkeypatch):
    portal, created = _load_portal(monkeypatch, {"EGID Investor"})
    try:
        portal.create_professional_service_request(["Engineering"])
    except Exception as exc:
        assert "JSON object" in str(exc)
    else:
        raise AssertionError("A non-object request body must be rejected.")
    assert created == {}


def test_non_text_service_description_is_rejected(monkeypatch):
    portal, created = _load_portal(monkeypatch, {"EGID Investor"})
    try:
        portal.create_professional_service_request({
            "service_category": "Engineering",
            "description": {"unexpected": "object"},
        })
    except Exception as exc:
        assert "must be text values" in str(exc)
    else:
        raise AssertionError("A non-text description must be rejected.")
    assert created == {}
