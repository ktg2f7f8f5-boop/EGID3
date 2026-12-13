from pathlib import Path
import ast
import json


def test_python_sources_parse():
    for path in Path("egid").rglob("*.py"):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def test_doctype_json_is_valid():
    for path in Path("egid").rglob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))


def test_public_asset_api_is_allowlisted_and_published_only():
    source = Path("egid/api/assets.py").read_text(encoding="utf-8")
    assert '@frappe.whitelist(allow_guest=True)' in source
    assert 'filters={"listing_status": "Published"}' in source
    assert "PUBLIC_ASSET_FIELDS" in source
    assert "owner_investor" not in source


def test_asset_status_transition_is_server_gated():
    source = Path("egid/industrial_marketplace/doctype/industrial_asset/industrial_asset.py").read_text(encoding="utf-8")
    assert 'target_status == "Approved"' in source
    assert 'target_status == "Published"' in source
    assert "frappe.flags.egid_asset_transition = True" in source
    assert "doc.save(ignore_permissions=True)" in source


def test_v4_opportunity_gis_marks_unverified_coordinates_and_survey_dimensions():
    source = Path("frontend/egid-opportunity-gis.js").read_text(encoding="utf-8")
    root_html = Path("index.html").read_text(encoding="utf-8")
    site_html = Path("site/index.html").read_text(encoding="utf-8")
    assert 'asset.coordinateStatus === "Verified"' in source
    assert 'return { lat: pair[0], lng: pair[1], verified: verified' in source
    assert 'asset.surveyUnits === "m" ? localArea(points) : null' in source
    assert "إحداثيات مرجعية غير معتمدة" in source
    assert "وحدات CAD غير مؤكدة" in source
    assert "frontend/egid-opportunity-gis.js" in root_html
    assert "frontend/egid-opportunity-gis.js" in site_html
    assert "coordinateStatus: 'Submitted'" in root_html
    assert "surveyUnits: 'Unknown'" in root_html
    assert "status: 'قيد التحقق'" in root_html
    assert "P1–P4 معتمد مساحياً" not in root_html
    assert "P1–P4 معتمد مساحياً" not in site_html


def test_pages_preview_stages_local_frontend_scripts_before_upload():
    workflow = Path(".github/workflows/pages-preview.yml").read_text(encoding="utf-8")
    assert '"frontend/**"' in workflow
    assert "cp -R frontend/. site/frontend/" in workflow
    assert 'path: site' in workflow
    for name in (
        "egid-opportunity-gis.js",
        "egid-api-adapter.js",
        "egid-v4-frappe-bridge.js",
        "egid-expert-sessions.js",
        "egid-professional-services.js",
    ):
        assert name in workflow
