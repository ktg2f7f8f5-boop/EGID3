/* Expert session coordination UI for EGID v4.
 * Uses the authenticated Frappe API adapter; server permissions remain authoritative.
 */
(function (root) {
  "use strict";
  const TYPES = ["Consultation", "Technical Review", "Legal Consultation", "Financial Consultation", "Engineering Consultation", "Licensing Consultation", "Other"];
  const STATUSES = ["Proposed", "Confirmed", "Rescheduled", "Cancelled", "Completed"];
  const MODES = ["Online", "In Person", "Phone"];
  const el = (tag, attrs, value) => {
    const node = document.createElement(tag);
    Object.entries(attrs || {}).forEach(([key, val]) => {
      if (key === "className") node.className = val;
      else if (key === "text") node.textContent = val;
      else if (key === "style") node.style.cssText = val;
      else if (key.startsWith("on") && typeof val === "function") node.addEventListener(key.slice(2).toLowerCase(), val);
      else node.setAttribute(key, val);
    });
    if (value !== undefined && value !== null) node.textContent = value;
    return node;
  };
  const input = (label, type, name, required) => {
    const wrap = el("label", { className: "egid-session-field" });
    wrap.append(el("span", {}, label));
    const control = el("input", { type, name, required: required ? "required" : "" });
    if (type === "datetime-local") control.step = "900";
    wrap.append(control);
    return wrap;
  };
  const select = (label, name, options) => {
    const wrap = el("label", { className: "egid-session-field" });
    wrap.append(el("span", {}, label));
    const control = el("select", { name });
    options.forEach((item, index) => control.append(el("option", { value: item, text: item, ...(index === 0 ? { selected: "selected" } : {}) })));
    wrap.append(control);
    return wrap;
  };
  const value = (form, name) => form.elements.namedItem(name)?.value?.trim() || "";
  const toServerDate = (local) => local ? new Date(local).toISOString() : "";
  const fromServerDate = (raw) => raw ? new Date(String(raw).replace(" ", "T")).toLocaleString() : "—";
  const safe = (v) => String(v || "—");
  function init() {
    if (!root.EGIDApi || document.getElementById("egid-expert-sessions")) return;
    const anchor = document.getElementById("market-grid") || document.querySelector("main") || document.body;
    const panel = el("section", { id: "egid-expert-sessions", className: "card" });
    panel.style.cssText = "margin:16px 0;padding:16px;border:1px solid var(--accent-dim,#526477);border-radius:14px";
    const heading = el("div", { style: "display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap" });
    heading.append(el("h2", { text: "مواعيد الخبراء والاستشاريين", style: "margin:0;font-size:18px" }));
    const refresh = el("button", { type: "button", className: "btn-sm primary", text: "تحديث المواعيد" });
    heading.append(refresh);
    const note = el("p", { text: "اطلب جلسة مرتبطة بطلب خدمة قائم، وتابع المقترحات والتأكيدات وإعادة الجدولة من مكان واحد.", style: "font-size:13px;color:var(--text-muted);margin:8px 0 14px" });
    const form = el("form", { style: "display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px;padding:12px;background:var(--surface-2,rgba(120,130,140,.08));border-radius:12px" });
    form.append(input("رقم طلب الخدمة المهنية", "text", "service_request", true));
    form.append(select("نوع الجلسة", "session_type", TYPES));
    form.append(input("الوقت المفضل من", "datetime-local", "preferred_start", false));
    form.append(input("الوقت المفضل إلى", "datetime-local", "preferred_end", false));
    form.append(select("طريقة الجلسة", "session_mode", MODES));
    const notes = el("label", { className: "egid-session-field", style: "grid-column:1/-1" });
    notes.append(el("span", {}, "ملاحظات للخبير"));
    notes.append(el("textarea", { name: "investor_notes", rows: "2", maxlength: "2000", placeholder: "اكتب ملخصاً مختصراً لما تحتاج مناقشته" }));
    form.append(notes);
    const submit = el("button", { type: "submit", className: "btn-sm primary", text: "إرسال طلب الجلسة" });
    submit.style.cssText = "justify-self:start";
    form.append(submit);
    const feedback = el("div", { role: "status", "aria-live": "polite", style: "font-size:12px;margin:10px 0;color:var(--text-muted)" });
    const calendarPanel = el("section", { style: "margin:12px 0;padding:12px;border:1px solid var(--border,#667085);border-radius:12px" });
    calendarPanel.append(el("h3", { text: "تقويم الجلسات — الأيام السبعة القادمة", style: "font-size:16px;margin:0 0 8px" }));
    const calendarGrid = el("div", { style: "display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:8px" });
    calendarPanel.append(calendarGrid);
    const list = el("div", { style: "display:grid;gap:10px;margin-top:12px" });
    const availabilityPanel = el("section", { style: "margin-top:18px;padding:12px;border:1px solid var(--border,#667085);border-radius:12px" });
    availabilityPanel.append(el("h3", { text: "ساعات توافر الخبراء الأسبوعية", style: "font-size:16px;margin:0 0 6px" }));
    availabilityPanel.append(el("p", { text: "يستطيع الخبير تسجيل الفترات المتاحة له، ويمكن للموظف المختص إدارة توافر الخبراء.", style: "font-size:12px;color:var(--text-muted)" }));
    const availabilityForm = el("form", { style: "display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px" });
    availabilityForm.append(input("حساب الخبير (للموظف)", "text", "expert_user", false));
    availabilityForm.append(select("اليوم", "weekday", ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]));
    availabilityForm.append(input("من الساعة", "time", "start_time", true));
    availabilityForm.append(input("إلى الساعة", "time", "end_time", true));
    availabilityForm.append(input("ساري من (اختياري)", "date", "valid_from", false));
    availabilityForm.append(input("ساري حتى (اختياري)", "date", "valid_until", false));
    availabilityForm.append(select("طريقة الجلسة", "session_mode", ["Any", ...MODES]));
    const enabledWrap = el("label", { className: "egid-session-field" });
    enabledWrap.append(el("span", {}, "تفعيل الفترة"));
    enabledWrap.append(el("input", { type: "checkbox", name: "enabled", checked: "checked" }));
    availabilityForm.append(enabledWrap);
    const availabilitySave = el("button", { type: "submit", className: "btn-sm primary", text: "إضافة فترة التوافر" });
    availabilityForm.append(availabilitySave);
    const availabilityFeedback = el("div", { role: "status", "aria-live": "polite", style: "font-size:12px;margin:8px 0;color:var(--text-muted)" });
    const availabilityList = el("div", { style: "display:grid;gap:6px" });
    availabilityPanel.append(availabilityForm, availabilityFeedback, availabilityList);
    panel.append(heading, note, form, feedback, calendarPanel, list, availabilityPanel);
    if (anchor === document.body) anchor.append(panel); else anchor.after(panel);

    function statusText(row) {
      return [row.session_status, row.session_type, row.session_mode, row.expert_user ? "الخبير: " + row.expert_user : "بانتظار تعيين خبير",
        "الموعد: " + fromServerDate(row.scheduled_start), "إلى: " + fromServerDate(row.scheduled_end),
        row.meeting_url ? "رابط الاجتماع: " + row.meeting_url : "", row.location ? "المكان: " + row.location : ""].filter(Boolean).join(" · ");
    }
    async function load() {
      feedback.textContent = "جارٍ تحميل المواعيد…";
      list.replaceChildren();
      const result = await root.EGIDApi.listMyExpertSessions();
      if (result.source !== "backend" || !Array.isArray(result.data)) {
        feedback.textContent = result.error ? "تعذر تحميل المواعيد: " + result.error : "يلزم تفعيل اتصال Frappe وتسجيل الدخول لعرض المواعيد الفعلية.";
        return;
      }
      feedback.textContent = result.data.length ? "المواعيد المسجلة: " + result.data.length : "لا توجد جلسات مسجلة حتى الآن.";
      calendarGrid.replaceChildren();
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      for (let offset = 0; offset < 7; offset += 1) {
        const day = new Date(today);
        day.setDate(today.getDate() + offset);
        const key = [day.getFullYear(), String(day.getMonth() + 1).padStart(2, "0"), String(day.getDate()).padStart(2, "0")].join("-");
        const dayCard = el("div", { style: "min-height:84px;padding:8px;border:1px solid var(--border,#667085);border-radius:9px;background:var(--surface-2,rgba(120,130,140,.05))" });
        dayCard.append(el("strong", { text: day.toLocaleDateString("ar-EG", { weekday: "long", day: "numeric", month: "short" }), style: "font-size:12px" }));
        const sessions = result.data.filter((item) => {
          if (!item.scheduled_start) return false;
          const date = new Date(String(item.scheduled_start).replace(" ", "T"));
          return !Number.isNaN(date.getTime()) && [date.getFullYear(), String(date.getMonth() + 1).padStart(2, "0"), String(date.getDate()).padStart(2, "0")].join("-") === key;
        });
        if (!sessions.length) dayCard.append(el("p", { text: "لا توجد جلسات", style: "font-size:11px;color:var(--text-muted);margin:8px 0 0" }));
        sessions.forEach((item) => {
          const time = new Date(String(item.scheduled_start).replace(" ", "T")).toLocaleTimeString("ar-EG", { hour: "2-digit", minute: "2-digit" });
          dayCard.append(el("p", { text: time + " · " + safe(item.name) + " · " + safe(item.session_status), style: "font-size:11px;margin:7px 0 0;padding-top:6px;border-top:1px solid var(--border,#667085)" }));
        });
        calendarGrid.append(dayCard);
      }
      result.data.forEach((row) => {
        const card = el("article", { style: "padding:12px;border:1px solid var(--border,#667085);border-radius:10px" });
        card.append(el("strong", { text: safe(row.name) + " · " + safe(row.session_status) }));
        card.append(el("p", { text: statusText(row), style: "font-size:12px;color:var(--text-muted);margin:6px 0" }));
        if (row.investor_notes) card.append(el("p", { text: "ملاحظات العميل: " + row.investor_notes, style: "font-size:12px" }));
        const controls = el("form", { style: "display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:8px;margin-top:8px" });
        controls.append(select("الإجراء / الحالة", "session_status", ["", ...STATUSES]));
        controls.append(input("موعد الجلسة من", "datetime-local", "scheduled_start", false));
        controls.append(input("موعد الجلسة إلى", "datetime-local", "scheduled_end", false));
        controls.append(input("حساب الخبير (للموظف المختص)", "text", "expert_user", false));
        controls.append(select("طريقة الجلسة", "session_mode", ["", ...MODES]));
        controls.append(input("الموقع أو رابط الاجتماع", "text", "meeting_url", false));
        const save = el("button", { type: "submit", className: "btn-sm", text: "حفظ تحديث الجلسة" });
        controls.append(save);
        controls.addEventListener("submit", async (event) => {
          event.preventDefault();
          save.disabled = true;
          feedback.textContent = "جارٍ حفظ التحديث…";
          const patch = {};
          if (value(controls, "session_status")) patch.session_status = value(controls, "session_status");
          const start = value(controls, "scheduled_start"), end = value(controls, "scheduled_end");
          if (start || end) { patch.scheduled_start = toServerDate(start); patch.scheduled_end = toServerDate(end); }
          if (value(controls, "expert_user")) patch.expert_user = value(controls, "expert_user");
          if (value(controls, "session_mode")) patch.session_mode = value(controls, "session_mode");
          if (value(controls, "meeting_url")) {
            const v = value(controls, "meeting_url");
            if (/^https?:\/\//i.test(v)) patch.meeting_url = v;
            else patch.location = v;
          }
          const saved = await root.EGIDApi.manageExpertSession(row.name, patch);
          save.disabled = false;
          if (saved.source === "backend" && saved.data) {
            feedback.textContent = "تم حفظ التحديث.";
            await load();
          } else feedback.textContent = "لم يتم الحفظ. تحقق من صلاحية الحساب والحقول المطلوبة." + (saved.error ? " " + saved.error : "");
        });
        card.append(controls);
        list.append(card);
      });
    }
    async function loadAvailability() {
      availabilityList.replaceChildren();
      const expert = value(availabilityForm, "expert_user");
      const result = await root.EGIDApi.listMyExpertAvailability(expert);
      if (result.source !== "backend" || !Array.isArray(result.data)) {
        availabilityFeedback.textContent = result.error ? "إدارة التوافر متاحة للخبراء والموظفين المخولين فقط." : "سجّل الدخول بحساب خبير أو موظف مخول لإدارة التوافر.";
        return;
      }
      availabilityFeedback.textContent = result.data.length ? "فترات التوافر المسجلة: " + result.data.length : "لم تسجل فترات توافر لهذا الخبير بعد.";
      result.data.forEach((slot) => {
        const row = el("div", { style: "display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;padding:8px;border:1px solid var(--border,#667085);border-radius:8px" });
        row.append(el("span", { text: [slot.weekday, String(slot.start_time).slice(0,5) + "–" + String(slot.end_time).slice(0,5), slot.session_mode || "Any", Number(slot.enabled) ? "مفعلة" : "موقوفة", slot.valid_from || "", slot.valid_until || ""].filter(Boolean).join(" · ") }));
        const remove = el("button", { type: "button", className: "btn-sm", text: "حذف" });
        remove.addEventListener("click", async () => {
          remove.disabled = true;
          const deleted = await root.EGIDApi.deleteExpertAvailability(slot.name);
          availabilityFeedback.textContent = deleted.source === "backend" ? "تم حذف فترة التوافر." : "تعذر حذف الفترة؛ تحقق من الصلاحيات.";
          await loadAvailability();
        });
        row.append(remove);
        availabilityList.append(row);
      });
    }
    availabilityForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      availabilitySave.disabled = true;
      availabilityFeedback.textContent = "جارٍ حفظ فترة التوافر…";
      const payload = {
        weekday: value(availabilityForm, "weekday"),
        start_time: value(availabilityForm, "start_time"),
        end_time: value(availabilityForm, "end_time"),
        session_mode: value(availabilityForm, "session_mode"),
        enabled: availabilityForm.elements.namedItem("enabled").checked ? 1 : 0
      };
      ["expert_user","valid_from","valid_until"].forEach((key) => { if (value(availabilityForm,key)) payload[key] = value(availabilityForm,key); });
      const saved = await root.EGIDApi.saveExpertAvailability(payload);
      availabilitySave.disabled = false;
      availabilityFeedback.textContent = saved.source === "backend" && saved.data ? "تم حفظ فترة التوافر." : "تعذر الحفظ. تأكد من صلاحيات الحساب وصحة الفترة.";
      if (saved.source === "backend") {
        availabilityForm.reset();
        await loadAvailability();
      }
    });
    availabilityForm.elements.namedItem("expert_user").addEventListener("change", loadAvailability);
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      submit.disabled = true;
      feedback.textContent = "جارٍ إرسال طلب الجلسة…";
      const start = value(form, "preferred_start"), end = value(form, "preferred_end");
      const payload = {
        service_request: value(form, "service_request"),
        session_type: value(form, "session_type"),
        session_mode: value(form, "session_mode"),
        investor_notes: value(form, "investor_notes")
      };
      if (start || end) { payload.preferred_start = toServerDate(start); payload.preferred_end = toServerDate(end); }
      const result = await root.EGIDApi.requestExpertSession(payload);
      submit.disabled = false;
      if (result.source === "backend" && result.data) {
        form.reset();
        feedback.textContent = "تم تسجيل طلب الجلسة برقم " + safe(result.data.name) + ".";
        await load();
      } else feedback.textContent = "تعذر إرسال الطلب. تأكد من تسجيل الدخول وربط رقم طلب خدمة يخص حسابك." + (result.error ? " " + result.error : "");
    });
    refresh.addEventListener("click", async () => { await load(); await loadAvailability(); });
    load();
    loadAvailability();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init, { once: true });
  else init();
})(window);
