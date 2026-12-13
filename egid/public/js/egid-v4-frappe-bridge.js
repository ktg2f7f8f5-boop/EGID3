(function () {
  "use strict";

  const API_METHODS = {
    health: "egid.api.health.ping",
    assets: "egid.api.assets.list_published_assets"
  };

  function currentApiInput() {
    return document.getElementById("cms-api-url");
  }

  function currentApiUrl() {
    return String(currentApiInput()?.value || window.EGID_V4_CONFIG?.apiBaseUrl || window.location.origin).trim().replace(/\/$/, "");
  }

  function ensureStatus() {
    let node = document.getElementById("egid-backend-status");
    if (node?.isConnected) return node;
    if (!node) node = document.createElement("div");
    node.id = "egid-backend-status";
    node.setAttribute("role", "status");
    node.setAttribute("aria-live", "polite");
    node.style.cssText = "padding:10px 12px;border:1px solid var(--accent-dim, #526477);border-radius:10px;margin:8px 0;font-size:13px";
    const input = currentApiInput();
    const anchor = input?.closest(".field") || input?.parentElement;
    if (anchor?.parentElement) anchor.parentElement.insertAdjacentElement("afterend", node);
    return node;
  }

  function renderStatus() {
    const node = ensureStatus();
    if (!node.isConnected) return;
    const s = window.EGIDApi?.status?.() || {};
    const live = s.online && s.mode === "connected";
    [["login-role", !live], ["reg-role", !live], ["reg-pass", !live]].forEach(function (entry) {
      const control = document.getElementById(entry[0]);
      const field = control?.closest(".field");
      if (field) field.style.display = entry[1] ? "" : "none";
    });
    node.textContent = live && !s.error
      ? "🟢 متصل بخادم Frappe — استجابة API سليمة."
      : live && s.error
        ? "🟠 وصلنا إلى خادم Frappe لكن الطلب لم يكتمل: " + String(s.error).slice(0, 140)
        : "🟡 وضع تجريبي محلي — لا يتم إرسال البيانات إلى الخادم." + (s.error ? " · " + String(s.error).slice(0, 140) : "");
  }

  function configure() {
    if (!window.EGIDApi) return;
    const declared = window.EGID_V4_CONFIG?.features || {};
    const ready = window.__EGID_FRAPPE_HEALTH_OK === true;
    const features = Object.keys(declared).reduce(function (active, key) {
      active[key] = ready && declared[key] === true;
      return active;
    }, { backend: ready });
    window.EGIDApi.configure({ apiBaseUrl: currentApiUrl(), features: features });
    renderStatus();
  }

  async function probeBackend() {
    const url = currentApiUrl();
    window.__EGID_FRAPPE_HEALTH_OK = false;
    configure();
    if (!url) return { source: "demo", data: null };
    try {
      const response = await fetch(url + "/api/method/" + API_METHODS.health, {
        method: "GET",
        credentials: "include",
        headers: { Accept: "application/json" }
      });
      const body = await response.json().catch(function () { return {}; });
      if (!response.ok || body.exc || body.message?.ok !== true) {
        throw new Error(body.message || ("HTTP " + response.status));
      }
      window.__EGID_FRAPPE_HEALTH_OK = true;
      configure();
      const result = await window.EGIDApi.checkHealth();
      renderStatus();
      return result;
    } catch (error) {
      window.__EGID_FRAPPE_HEALTH_OK = false;
      configure();
      renderStatus();
      return { source: "demo", data: null, error: String(error && error.message || error) };
    }
  }

  function installHealthCheck() {
    window.testCloudBridgeHealth = async function () {
      const result = await probeBackend();
      renderStatus();
      if (typeof window.toast === "function") {
        window.toast(result.source === "backend" && result.data?.ok
          ? "تم الاتصال بخادم Frappe بنجاح."
          : "تعذر الاتصال بخادم Frappe؛ تم الاحتفاظ بالوضع التجريبي.");
      }
    };
  }

  function installSaveHook() {
    if (window.__EGID_V4_SAVE_HOOKED || typeof window.saveCloudBridgeConfig !== "function") return;
    const original = window.saveCloudBridgeConfig;
    window.saveCloudBridgeConfig = function () {
      const result = original.apply(this, arguments);
      window.__EGID_FRAPPE_HEALTH_OK = false;
      configure();
      probeBackend();
      return result;
    };
    window.__EGID_V4_SAVE_HOOKED = true;
  }

  function installCatalog() {
    const marketGrid = document.getElementById("market-grid");
    if (!marketGrid || document.getElementById("egid-live-catalog-card")) return;
    const card = document.createElement("section");
    card.id = "egid-live-catalog-card";
    card.className = "card";
    card.style.cssText = "margin-top:14px;padding:12px";
    const head = document.createElement("div");
    head.style.cssText = "display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap";
    const title = document.createElement("strong");
    title.textContent = "🔗 الأصول المنشورة من قاعدة EGID المركزية";
    const button = document.createElement("button");
    button.type = "button";
    button.className = "btn-sm primary";
    button.textContent = "تحميل الأصول المنشورة من الخادم";
    const output = document.createElement("div");
    output.id = "egid-live-catalog";
    output.style.cssText = "margin-top:10px;font-size:12px;color:var(--text-muted)";
    output.textContent = "البيانات التجريبية مستقلة؛ لن يتم استبدالها ببيانات الخادم.";
    button.addEventListener("click", async function () {
      configure();
      output.textContent = "جارٍ طلب الأصول المنشورة من خادم EGID…";
      const result = await window.EGIDApi.listPublishedAssets(0, 50);
      output.replaceChildren();
      if (result.source !== "backend" || !result.data) {
        output.textContent = "لا يوجد اتصال مؤكد بالخادم. لم يتم استبدال بيانات السوق التجريبية.";
        renderStatus();
        return;
      }
      const rows = result.data.items || [];
      if (!rows.length) output.textContent = "لا توجد أصول منشورة على الخادم حتى الآن.";
      rows.forEach(function (asset) {
        const row = document.createElement("div");
        row.className = "doc-row";
        row.style.cssText = "display:flex;justify-content:space-between;gap:10px;align-items:center;flex-wrap:wrap";
        const details = document.createElement("div");
        const name = document.createElement("strong");
        name.textContent = asset.asset_title || asset.name || "";
        const meta = document.createElement("div");
        meta.style.cssText = "color:var(--text-muted);font-size:11px";
        meta.textContent = [asset.asset_type, asset.governorate, asset.industrial_zone].filter(Boolean).join(" · ");
        details.append(name, meta);
        const facts = document.createElement("div");
        facts.style.cssText = "text-align:left;white-space:nowrap";
        facts.textContent = [asset.area_sqm ? Number(asset.area_sqm).toLocaleString() + " م²" : "", asset.asking_price ? Number(asset.asking_price).toLocaleString() + " " + (asset.currency || "") : ""].filter(Boolean).join(" · ");
        row.append(details, facts);
        output.append(row);
      });
      renderStatus();
    });
    head.append(title, button);
    card.append(head, output);
    marketGrid.after(card);
  }

  function loadExpertSessions() {
    if (document.getElementById("egid-expert-sessions-script")) return;
    const bridgeScript = document.querySelector('script[src*="egid-v4-frappe-bridge.js"]');
    const src = bridgeScript ? new URL("egid-expert-sessions.js", bridgeScript.src).href : "frontend/egid-expert-sessions.js";
    const script = document.createElement("script");
    script.id = "egid-expert-sessions-script";
    script.src = src;
    script.defer = true;
    script.onerror = function () {
      const node = document.getElementById("egid-backend-status");
      if (node) node.textContent += " · تعذر تحميل واجهة تنسيق جلسات الخبراء.";
    };
    document.head.append(script);
  }

  function loadProfessionalServices() {
    if (document.getElementById("egid-professional-services-script")) return;
    const bridgeScript = document.querySelector('script[src*="egid-v4-frappe-bridge.js"]');
    const src = bridgeScript ? new URL("egid-professional-services.js", bridgeScript.src).href : "frontend/egid-professional-services.js";
    const script = document.createElement("script");
    script.id = "egid-professional-services-script";
    script.src = src;
    script.defer = true;
    script.onerror = function () {
      const node = document.getElementById("egid-backend-status");
      if (node) node.textContent += " · تعذر تحميل واجهة طلبات الخدمات المهنية.";
    };
    document.head.append(script);
  }

  function init() {
    if (!window.EGIDApi) return;
    configure();
    loadExpertSessions();
    loadProfessionalServices();
    installHealthCheck();
    installSaveHook();
    installCatalog();
    probeBackend();

    const observer = new MutationObserver(function () {
      installSaveHook();
      installCatalog();
      if (currentApiInput() && !document.getElementById("egid-backend-status")?.isConnected) renderStatus();
    });
    observer.observe(document.documentElement, { childList: true, subtree: true });
    window.addEventListener("egid:connection-change", renderStatus);
    window.addEventListener("pageshow", probeBackend);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init, { once: true });
  else init();
})();
