(function () {
  "use strict";
  function init() {
    if (!window.EGIDApi) return;
    const apiInput = document.getElementById("cms-api-url");
    const status = document.getElementById("egid-backend-status") || (function () {
      const n = document.createElement("div");
      n.id = "egid-backend-status";
      n.setAttribute("role", "status");
      n.setAttribute("aria-live", "polite");
      n.style.cssText = "padding:10px 12px;border:1px solid var(--accent-dim);border-radius:10px;margin:8px 0;font-size:13px";
      apiInput?.closest(".field")?.parentElement?.after(n);
      return n;
    })();
    function renderStatus(s) {
      if (!status) return;
      status.textContent = s && s.online && s.mode === "connected"
        ? "🟢 متصل بخادم Frappe — تم التحقق من استجابة API."
        : "🟡 وضع تجريبي محلي — البيانات غير متزامنة مع الخادم" + (s && s.error ? " · " + String(s.error).slice(0, 140) : "");
    }
    window.addEventListener("egid:connection-change", e => renderStatus(e.detail));
    const currentUrl = () => (apiInput?.value || "").trim();
    window.EGIDApi.configure({ apiBaseUrl: currentUrl(), features: { backend: true } });
    renderStatus(window.EGIDApi.status());

    const oldSave = window.saveCloudBridgeConfig;
    if (typeof oldSave === "function") window.saveCloudBridgeConfig = function () {
      oldSave();
      window.EGIDApi.configure({ apiBaseUrl: currentUrl(), features: { backend: true } });
      renderStatus(window.EGIDApi.status());
    };
    window.testCloudBridgeHealth = async function () {
      window.EGIDApi.configure({ apiBaseUrl: currentUrl(), features: { backend: true } });
      if (!currentUrl()) {
        renderStatus(window.EGIDApi.status());
        if (typeof window.toast === "function") window.toast("أدخل رابط موقع Frappe أولاً؛ سيظل النظام في الوضع التجريبي.");
        return;
      }
      const result = await window.EGIDApi.checkHealth();
      renderStatus(window.EGIDApi.status());
      if (typeof window.toast === "function") window.toast(result.source === "backend" && result.data?.ok
        ? "تم الاتصال بخادم Frappe بنجاح."
        : "تعذر الاتصال بخادم Frappe؛ تم الاحتفاظ بالوضع التجريبي.");
    };

    const marketGrid = document.getElementById("market-grid");
    if (marketGrid && !document.getElementById("egid-live-catalog-card")) {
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
        output.textContent = "جارٍ طلب الأصول المنشورة من خادم EGID…";
        const result = await window.EGIDApi.listPublishedAssets(0, 50);
        output.replaceChildren();
        if (result.source !== "backend" || !result.data) {
          output.textContent = "لا يوجد اتصال مؤكد بالخادم. لم يتم استبدال بيانات السوق التجريبية.";
          renderStatus(window.EGIDApi.status());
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
        renderStatus(window.EGIDApi.status());
      });
      head.append(title, button);
      card.append(head, output);
      marketGrid.after(card);
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();