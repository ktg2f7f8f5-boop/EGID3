/* EGID v4 integration adapter.
 * Deployment sets window.EGID_CONFIG before loading this file.
 * No host, API key or credential is hard-coded or persisted.
 */
(function (root) {
  "use strict";
  const defaults = { backend: false, investorPortal: false, brokerage: false, services: false, ownerAssets: false };
  const config = root.EGID_CONFIG || root.EGID_V4_CONFIG || {};
  let features = Object.assign({}, defaults, config.features || {});
  let baseUrl = String(config.apiBaseUrl || "").trim().replace(/\/$/, "");
  const state = { mode: "demo", online: false, checkedAt: null, error: null };
  function emit() { try { root.dispatchEvent(new CustomEvent("egid:connection-change", { detail: Object.assign({}, state) })); } catch (_) {} }
  function setState(patch) { Object.assign(state, patch, { checkedAt: new Date().toISOString() }); emit(); }
  async function request(method, payload, query) {
    if (!features.backend || !baseUrl) { setState({ mode: "demo", online: false, error: null }); return { source: "demo", data: null }; }
    const headers = { Accept: "application/json" };
    if (payload !== undefined) headers["Content-Type"] = "application/json";
    if (root.csrf_token) headers["X-Frappe-CSRF-Token"] = root.csrf_token;
    const suffix = query ? "?" + new URLSearchParams(query).toString() : "";
    let reachedServer = false;
    try {
      const response = await fetch(baseUrl + "/api/method/" + method + suffix, { method: payload === undefined ? "GET" : "POST", credentials: "include", headers, body: payload === undefined ? undefined : JSON.stringify(payload) });
      reachedServer = true;
      const body = await response.json().catch(() => ({}));
      if (!response.ok || body.exc) throw new Error(body._server_messages || body.message || ("HTTP " + response.status));
      setState({ mode: "connected", online: true, error: null });
      return { source: "backend", data: body.message };
    } catch (error) {
      if (reachedServer) {
        setState({ mode: "connected", online: true, error: String(error && error.message || error) });
        return { source: "backend", data: null, error: state.error };
      }
      setState({ mode: "demo", online: false, error: String(error && error.message || error) });
      return { source: "demo", data: null, error: state.error };
    }
  }
  const api = {
    configure: function (next) {
      next = next || {};
      if (Object.prototype.hasOwnProperty.call(next, "apiBaseUrl")) baseUrl = String(next.apiBaseUrl || "").trim().replace(/\/$/, "");
      if (next.features) features = Object.assign({}, features, next.features);
      setState({ mode: features.backend && baseUrl ? "not-checked" : "demo", online: false, error: null });
      return api.status();
    },
    config: function () { return { features: Object.assign({}, features), configured: !!baseUrl }; },
    status: function () { return Object.assign({}, state); },
    checkHealth: function () { return request("egid.api.health.ping"); },
    login: function (identifier, password) {
      return request("login", { usr: identifier, pwd: password });
    },
    logout: function () { return request("logout", {}); },
    submitInvestorRegistration: function (payload) {
      return request("egid.api.registration.submit_investor_registration", { payload: payload || {} });
    },
    listPublishedAssets: function (start, pageLength) { return request("egid.api.assets.list_published_assets", undefined, { start: String(start || 0), page_length: String(pageLength || 20) }); },
    listMyAssets: function (start, pageLength) {
      if (!features.ownerAssets) return Promise.resolve({ source: "demo", data: null });
      return request("egid.api.owner_assets.list_my_assets", undefined, { start: String(start || 0), page_length: String(pageLength || 20) });
    },
    createMyAsset: function (payload) {
      if (!features.ownerAssets) return Promise.resolve({ source: "demo", data: null });
      return request("egid.api.owner_assets.create_my_asset", { payload: payload || {} });
    },
    getMyPortal: function () { return features.investorPortal ? request("egid.api.portal.get_my_portal") : Promise.resolve({ source: "demo", data: null }); },
    createBrokerageRequest: function (payload) { return features.brokerage ? request("egid.api.portal.create_brokerage_request", { payload: payload || {} }) : Promise.resolve({ source: "demo", data: null }); },
    getProfessionalServiceCatalog: function () { return features.services ? request("egid.api.portal.get_professional_service_catalog") : Promise.resolve({ source: "demo", data: null }); },
    createProfessionalServiceRequest: function (payload) { return features.services ? request("egid.api.portal.create_professional_service_request", { payload: payload || {} }) : Promise.resolve({ source: "demo", data: null }); },
    transitionProfessionalServiceRequest: function (name, targetStatus, comment) { return features.services ? request("egid.api.portal.transition_professional_service_request", { name: name, target_status: targetStatus, comment: comment || "" }) : Promise.resolve({ source: "demo", data: null }); },
    assignProfessionalServiceRequest: function (name, assignedTo) { return features.services ? request("egid.api.portal.assign_professional_service_request", { name: name, assigned_to: assignedTo }) : Promise.resolve({ source: "demo", data: null }); },
    listMyProfessionalServiceRequests: function () {
      if (!features.services) return Promise.resolve({ source: "demo", data: null });
      return request("egid.api.portal.get_my_portal").then(function (result) {
        if (result.source === "backend" && result.data) return { source: "backend", data: result.data.service_requests || [] };
        return result;
      });
    },
    requestExpertSession: function (payload) { return features.services ? request("egid.api.expert_sessions.request_expert_session", { payload: payload || {} }) : Promise.resolve({ source: "demo", data: null }); },
    listMyExpertSessions: function () { return features.services ? request("egid.api.expert_sessions.get_my_expert_sessions") : Promise.resolve({ source: "demo", data: null }); },
    manageExpertSession: function (sessionName, payload) {
      return features.services ? request("egid.api.expert_sessions.manage_expert_session", { session_name: sessionName, payload: payload || {} }) : Promise.resolve({ source: "demo", data: null });
    },
    listMyExpertAvailability: function (expertUser) { return features.services ? request("egid.api.expert_sessions.get_my_expert_availability", undefined, expertUser ? { expert_user: expertUser } : undefined) : Promise.resolve({ source: "demo", data: null }); },
    saveExpertAvailability: function (payload) { return features.services ? request("egid.api.expert_sessions.save_expert_availability", { payload: payload || {} }) : Promise.resolve({ source: "demo", data: null }); },
    deleteExpertAvailability: function (name) { return features.services ? request("egid.api.expert_sessions.delete_expert_availability", { name: name }) : Promise.resolve({ source: "demo", data: null }); }
  };
  root.EGIDApi = Object.freeze(api);
  setState({ mode: features.backend && baseUrl ? "not-checked" : "demo", online: false, error: null });
})(window);
