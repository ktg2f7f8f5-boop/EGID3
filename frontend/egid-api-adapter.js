/* EGID v4 integration adapter.
 * Define window.EGID_CONFIG before loading:
 * { apiBaseUrl: "https://your-frappe-site", features: { backend: true } }
 * No host or credentials are hard-coded or persisted here.
 */
(function (root) {
  "use strict";
  const config = root.EGID_CONFIG || {};
  const features = Object.assign({ backend: false, investorPortal: false, brokerage: false, services: false }, config.features || {});
  const state = { mode: "demo", online: false, checkedAt: null, error: null };
  const baseUrl = String(config.apiBaseUrl || "").trim().replace(/\/$/, "");

  function emit() {
    try { root.dispatchEvent(new CustomEvent("egid:connection-change", { detail: Object.assign({}, state) })); } catch (_) {}
  }
  function setState(patch) {
    Object.assign(state, patch, { checkedAt: new Date().toISOString() });
    emit();
  }
  async function request(method, payload) {
    if (!features.backend || !baseUrl) {
      setState({ mode: "demo", online: false, error: null });
      return { source: "demo", data: null };
    }
    const headers = { "Accept": "application/json" };
    if (payload !== undefined) headers["Content-Type"] = "application/json";
    if (root.csrf_token) headers["X-Frappe-CSRF-Token"] = root.csrf_token;
    try {
      const response = await fetch(baseUrl + "/api/method/" + method, {
        method: payload === undefined ? "GET" : "POST",
        credentials: "include",
        headers,
        body: payload === undefined ? undefined : JSON.stringify(payload)
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok || body.exc) throw new Error(body._server_messages || body.message || ("HTTP " + response.status));
      setState({ mode: "connected", online: true, error: null });
      return { source: "backend", data: body.message };
    } catch (error) {
      setState({ mode: "demo", online: false, error: String(error && error.message || error) });
      return { source: "demo", data: null, error: state.error };
    }
  }
  const api = {
    config: { features: Object.assign({}, features), configured: !!baseUrl },
    status: function () { return Object.assign({}, state); },
    checkHealth: function () { return request("egid.api.health.ping"); },
    listPublishedAssets: function (start, pageLength) {
      const query = new URLSearchParams({ start: String(start || 0), page_length: String(pageLength || 20) });
      return request("egid.api.assets.list_published_assets?" + query.toString());
    },
    getMyPortal: function () {
      if (!features.investorPortal) return Promise.resolve({ source: "demo", data: null });
      return request("egid.api.portal.get_my_portal");
    },
    createBrokerageRequest: function (payload) {
      if (!features.brokerage) return Promise.resolve({ source: "demo", data: null });
      return request("egid.api.portal.create_brokerage_request", { payload: payload || {} });
    },
    createProfessionalServiceRequest: function (payload) {
      if (!features.services) return Promise.resolve({ source: "demo", data: null });
      return request("egid.api.portal.create_professional_service_request", { payload: payload || {} });
    }
  };
  root.EGIDApi = Object.freeze(api);
  setState({ mode: features.backend && baseUrl ? "not-checked" : "demo", online: false, error: null });
})(window);
