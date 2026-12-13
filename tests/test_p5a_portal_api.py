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
    created = {"audit_events": []}
    fake_audit = ModuleType("egid.audit")
    fake_audit.record_event = lambda *args: created["audit_events"].append(args)
    monkeypatch.setitem(sys.modules, "egid.audit", fake_audit)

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
    assert created["audit_events"] == [("Professional Service Request Created", "Professional Service Request", "SRV-00001", "service=Engineering")]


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
    assert created == {"audit_events": []}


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
    assert created == {"audit_events": []}



def test_professional_service_panel_is_connected_to_v4_bridge():
    adapter = (ROOT / "frontend/egid-api-adapter.js").read_text()
    bridge = (ROOT / "frontend/egid-v4-frappe-bridge.js").read_text()
    panel = (ROOT / "frontend/egid-professional-services.js").read_text()
    assert "getProfessionalServiceCatalog" in adapter
    assert "transitionProfessionalServiceRequest" in adapter
    assert "assignProfessionalServiceRequest" in adapter
    assert "createProfessionalServiceRequest" in adapter
    assert "listMyProfessionalServiceRequests" in adapter
    assert "egid.api.portal.create_professional_service_request" in adapter
    assert "loadProfessionalServices();" in bridge
    assert 'getElementById("page-services")' in panel
    assert "EGIDApi.getProfessionalServiceCatalog" in panel
    assert "service_code: serviceCode.value" in panel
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
    assert created == {"audit_events": []}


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
    assert created == {"audit_events": []}


def test_v4_service_catalog_has_all_thirteen_stable_codes(monkeypatch):
    portal, _ = _load_portal(monkeypatch, {"EGID Investor"})
    catalog = portal.get_professional_service_catalog()
    assert len(catalog) == 13
    assert [item["id"] for item in catalog] == [f"SRV-{n}" for n in range(1, 14)]
    assert catalog[0]["title_ar"] == "التراخيص والموافقات الحكومية"
    assert catalog[-1]["title_ar"] == "الإسكان والخدمات المساندة"


def test_catalog_service_request_derives_title_and_identity_on_server(monkeypatch):
    portal, created = _load_portal(monkeypatch, {"EGID Investor"})
    result = portal.create_professional_service_request({
        "service_code": "SRV-8",
        "description": "مراجعة التصميم الهندسي",
        "investor": "INV-ATTACK",
        "service_title": "عنوان يرسله العميل",
        "request_status": "Completed",
    })
    assert result["service_code"] == "SRV-8"
    assert result["service_title"] == "الهندسة والتصميم"
    assert created["values"]["investor"] == "INV-001"
    assert created["values"]["service_title"] == "الهندسة والتصميم"
    assert created["values"]["service_code"] == "SRV-8"
    assert created["values"]["request_status"] == "Submitted"


def test_unknown_catalog_service_code_is_rejected_before_insert(monkeypatch):
    portal, created = _load_portal(monkeypatch, {"EGID Investor"})
    try:
        portal.create_professional_service_request({"service_code": "SRV-999"})
    except Exception as exc:
        assert "Unsupported professional service code" in str(exc)
    else:
        raise AssertionError("Unknown service codes must be rejected.")
    assert created == {"audit_events": []}


def test_legacy_service_category_remains_supported(monkeypatch):
    portal, created = _load_portal(monkeypatch, {"EGID Investor"})
    result = portal.create_professional_service_request({"service_category": "Engineering"})
    assert result["request_status"] == "Submitted"
    assert created["values"]["service_category"] == "Engineering"
    assert created["values"]["service_code"] is None


def test_service_status_transition_requires_staff_and_valid_transition(monkeypatch):
    portal, _ = _load_portal(monkeypatch, {"EGID Case Officer"})
    class WorkflowDoc:
        name = "SRV-00001"
        request_status = "Submitted"
        def save(self, **kwargs):
            self.saved = kwargs
        def add_comment(self, *args):
            self.comment = args
    request = WorkflowDoc()
    portal.frappe.get_doc = lambda *args: request
    result = portal.transition_professional_service_request("SRV-00001", "Under Review", "تمت المراجعة")
    assert result["request_status"] == "Under Review"
    assert request.saved == {"ignore_permissions": True}
    try:
        portal.transition_professional_service_request("SRV-00001", "Completed")
    except Exception as exc:
        assert "transition is not allowed" in str(exc)
    else:
        raise AssertionError("Invalid state transitions must be rejected.")


def test_service_workflow_denies_non_staff_users(monkeypatch):
    portal, _ = _load_portal(monkeypatch, {"EGID Service Provider"})
    try:
        portal.transition_professional_service_request("SRV-00001", "Under Review")
    except Exception as exc:
        assert "Staff permission" in str(exc)
    else:
        raise AssertionError("A service provider must not manage request workflow.")


def test_service_assignment_requires_provider_role_and_records_assignee(monkeypatch):
    portal, _ = _load_portal(monkeypatch, {"EGID Manager"})
    class AssignmentDoc:
        name = "SRV-00001"
        assigned_to = None
        def save(self, **kwargs):
            self.saved = kwargs
        def add_comment(self, *args):
            self.comment = args
    request = AssignmentDoc()
    portal.frappe.get_doc = lambda *args: request
    portal.frappe.db.get_value = lambda *args: "provider@example.test"
    portal.frappe.get_roles = lambda user: ["EGID Manager"] if user == "investor@example.test" else ["EGID Service Provider"]
    result = portal.assign_professional_service_request(" SRV-00001 ", " provider@example.test ")
    assert result == {"name": "SRV-00001", "assigned_to": "provider@example.test"}
    assert request.saved == {"ignore_permissions": True}
    assert request.comment == ("Comment", "Assigned to provider@example.test")


def test_service_assignment_rejects_non_provider_user(monkeypatch):
    portal, _ = _load_portal(monkeypatch, {"EGID Manager"})
    portal.frappe.db.get_value = lambda *args: "ordinary@example.test"
    portal.frappe.get_roles = lambda user: ["EGID Manager"] if user == "investor@example.test" else ["EGID Investor"]
    try:
        portal.assign_professional_service_request("SRV-00001", "ordinary@example.test")
    except Exception as exc:
        assert "EGID Service Provider" in str(exc)
    else:
        raise AssertionError("Only EGID Service Providers can be assigned.")



def test_service_status_and_assignment_changes_emit_privacy_safe_audit_events(monkeypatch):
    portal, created = _load_portal(monkeypatch, {"EGID Manager"})

    class WorkflowDoc:
        name = "SRV-00001"
        request_status = "Submitted"
        assigned_to = None
        def save(self, **kwargs):
            self.saved = kwargs
        def add_comment(self, *args):
            self.comment = args

    request = WorkflowDoc()
    portal.frappe.get_doc = lambda *args: request
    portal.transition_professional_service_request("SRV-00001", "Under Review", "ملاحظة داخلية")
    portal.frappe.db.get_value = lambda *args: "provider@example.test"
    portal.frappe.get_roles = lambda user: ["EGID Manager"] if user == "investor@example.test" else ["EGID Service Provider"]
    portal.assign_professional_service_request("SRV-00001", "provider@example.test")

    assert created["audit_events"] == [
        ("Professional Service Request Status Changed", "Professional Service Request", "SRV-00001", "Submitted -> Under Review"),
        ("Professional Service Request Assigned", "Professional Service Request", "SRV-00001", "unassigned -> provider@example.test"),
    ]
