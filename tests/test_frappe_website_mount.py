from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_approved_v4_page_is_mounted_as_frappe_website_root():
    page = ROOT / "egid/www/index.html"
    assert page.is_file()
    source = page.read_text(encoding="utf-8")
    assert 'src="/assets/egid/js/egid-api-adapter.js"' in source
    assert 'src="/assets/egid/js/egid-v4-frappe-bridge.js"' in source
    assert 'src="./frontend/egid-api-adapter.js"' not in source
    assert 'src="./frontend/egid-v4-frappe-bridge.js"' not in source


def test_all_scripts_loaded_by_frappe_bridge_are_packaged():
    public_js = ROOT / "egid/public/js"
    for name in (
        "egid-api-adapter.js",
        "egid-v4-frappe-bridge.js",
        "egid-expert-sessions.js",
        "egid-professional-services.js",
    ):
        assert (public_js / name).is_file()

def test_bridge_reports_api_errors_without_false_green_connected_state():
    source = (ROOT / "frontend/egid-v4-frappe-bridge.js").read_text(encoding="utf-8")
    packaged = (ROOT / "egid/public/js/egid-v4-frappe-bridge.js").read_text(encoding="utf-8")
    assert source == packaged
    assert 's.mode === "connected" && !s.error' in source
    assert 'وصلنا إلى خادم Frappe لكن الطلب لم يكتمل' in source


def test_frappe_bridge_uses_same_origin_and_gates_live_features_on_health():
    page = (ROOT / "egid/www/index.html").read_text(encoding="utf-8")
    adapter = (ROOT / "egid/public/js/egid-api-adapter.js").read_text(encoding="utf-8")
    bridge = (ROOT / "egid/public/js/egid-v4-frappe-bridge.js").read_text(encoding="utf-8")
    config_at = page.index("window.EGID_V4_CONFIG")
    adapter_at = page.index('src="/assets/egid/js/egid-api-adapter.js"')
    assert config_at < adapter_at
    assert "apiBaseUrl: window.location.origin" in page
    assert "root.EGID_V4_CONFIG" in adapter
    assert "window.__EGID_FRAPPE_HEALTH_OK === true" in bridge
    assert "async function probeBackend()" in bridge
    assert 'body.message?.ok !== true' in bridge
    assert "window.addEventListener(\"pageshow\", probeBackend)" in bridge


def test_adapter_calls_only_existing_whitelisted_frappe_methods():
    import re

    adapter = (ROOT / "egid/public/js/egid-api-adapter.js").read_text(encoding="utf-8")
    assert adapter == (ROOT / "frontend/egid-api-adapter.js").read_text(encoding="utf-8")
    contracts = {
        "health.py": ["ping"],
        "assets.py": ["list_published_assets"],
        "owner_assets.py": ["list_my_assets", "create_my_asset"],
        "portal.py": [
            "get_my_portal",
            "create_brokerage_request",
            "get_professional_service_catalog",
            "create_professional_service_request",
            "transition_professional_service_request",
            "assign_professional_service_request",
        ],
        "expert_sessions.py": [
            "request_expert_session",
            "get_my_expert_sessions",
            "manage_expert_session",
            "get_my_expert_availability",
            "save_expert_availability",
            "delete_expert_availability",
        ],
    }
    for module, methods in contracts.items():
        source = (ROOT / "egid/api" / module).read_text(encoding="utf-8")
        for method in methods:
            assert re.search(
                r"@frappe\\.whitelist(?:\\([^\\n]*\\))?\\s*def "
                + re.escape(method)
                + r"\\s*\\(",
                source,
            ), f"{module}.{method} must be a whitelisted Frappe API method"
            assert f'"egid.api.{module[:-3]}.{method}"' in adapter
