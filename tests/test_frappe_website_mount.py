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
