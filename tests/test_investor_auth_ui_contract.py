from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_v4_connected_login_uses_frappe_session_and_session_owned_portal():
    page = (ROOT / "egid/www/index.html").read_text(encoding="utf-8")
    adapter = (ROOT / "frontend/egid-api-adapter.js").read_text(encoding="utf-8")
    assert "EGIDApi.login(ident, pass)" in page
    assert "EGIDApi.getMyPortal()" in page
    assert "await EGIDApi.logout()" in page
    assert "role: 'investor'" in page
    assert "submitInvestorRegistration" in adapter
    assert 'request("login", { usr: identifier, pwd: password })' in adapter


def test_connected_registration_never_sends_password_or_client_selected_role():
    page = (ROOT / "egid/www/index.html").read_text(encoding="utf-8")
    adapter = (ROOT / "frontend/egid-api-adapter.js").read_text(encoding="utf-8")
    registration = page[page.index("async function submitRegister()"):page.index("function enterApp(")]
    assert "full_name: name" in registration
    assert "investor_type: 'Individual'" in registration
    assert "pass" not in registration.split("if (window.EGIDApi", 1)[1].split("}", 1)[0]
    assert "rRole" not in registration
    assert "submit_investor_registration" in adapter
    assert "EGIDApi.status().online" in registration
