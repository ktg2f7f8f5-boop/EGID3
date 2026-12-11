/* Investor professional-service request panel for EGID v4. */
(function (root) {
  "use strict";
  const CATEGORIES = [
    ["SRV-1", "التراخيص والموافقات الحكومية"],
    ["SRV-2", "التسويق والمبيعات"],
    ["SRV-3", "الموارد البشرية"],
    ["SRV-4", "الخدمات القانونية"],
    ["SRV-5", "المحاسبة والضرائب والتمويل"],
    ["SRV-6", "المشتريات والتوريدات"],
    ["SRV-7", "الإنشاءات والمقاولات"],
    ["SRV-8", "الهندسة والتصميم"],
    ["SRV-9", "النقل واللوجستيات"],
    ["SRV-10", "الصناعات الوسيطة والتصنيع لدى الغير"],
    ["SRV-11", "الاستشارات ودراسات الجدوى"],
    ["SRV-12", "الترجمة وخدمات المستثمر الأجنبي"],
    ["SRV-13", "الإسكان والخدمات المساندة"]
  ];

  function node(tag, attrs, text) {
    const item = document.createElement(tag);
    Object.entries(attrs || {}).forEach(([key, value]) => {
      if (key === "className") item.className = value;
      else item.setAttribute(key, value);
    });
    if (text !== undefined) item.textContent = text;
    return item;
  }

  function init() {
    if (!root.EGIDApi || document.getElementById("egid-professional-service-requests")) return;
    const page = document.getElementById("page-services");
    if (!page) return;

    const panel = node("section", { id: "egid-professional-service-requests", className: "card" });
    panel.style.cssText = "margin:14px 0;padding:14px;border:1px solid var(--accent-dim,#526477);border-radius:14px";
    panel.append(node("h3", { style: "margin:0 0 6px;font-size:17px" }, "طلبات الخدمات المهنية"));
    panel.append(node("p", { style: "font-size:12px;color:var(--text-muted);margin:0 0 12px" },
      "أرسل طلب خدمة مرتبطًا بحساب المستثمر، وتابع حالته من نفس الصفحة. يتم تحديد هوية المستثمر وحالة الطلب من الخادم."));

    const form = node("form", { style: "display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;padding:12px;background:var(--surface-2,rgba(120,130,140,.06));border-radius:10px" });
    const categoryLabel = node("label", { style: "display:grid;gap:5px;font-size:12px" }, "الخدمة المطلوبة");
    const serviceCode = node("select", { name: "service_code", required: "required" });
    serviceCode.append(node("option", { value: "" }, "اختر الخدمة المطلوبة"));
    CATEGORIES.forEach(([value, label]) => serviceCode.append(node("option", { value }, label)));
    categoryLabel.append(serviceCode);
    form.append(categoryLabel);

    const descriptionLabel = node("label", { style: "grid-column:1/-1;display:grid;gap:5px;font-size:12px" }, "وصف الطلب");
    const description = node("textarea", { name: "description", rows: "3", maxlength: "5000", placeholder: "اكتب المطلوب والنتيجة المتوقعة وأي تفاصيل أساسية..." });
    descriptionLabel.append(description);
    form.append(descriptionLabel);

    const submit = node("button", { type: "submit", className: "btn-sm primary" }, "إرسال طلب الخدمة");
    submit.style.cssText = "justify-self:start";
    form.append(submit);
    const feedback = node("div", { role: "status", "aria-live": "polite", style: "font-size:12px;margin:10px 0;color:var(--text-muted)" }, "تُعرض الطلبات الفعلية بعد تفعيل ربط الخدمات وتسجيل الدخول بحساب مستثمر.");
    const list = node("div", { style: "display:grid;gap:8px;margin-top:10px" });
    panel.append(form, feedback, list);

    const heading = page.querySelector(".card-title")?.parentElement;
    if (heading?.nextElementSibling) page.insertBefore(panel, heading.nextElementSibling);
    else page.append(panel);

    async function loadCatalog() {
      const result = await root.EGIDApi.getProfessionalServiceCatalog();
      if (result.source === "backend" && Array.isArray(result.data) && result.data.length) {
        serviceCode.replaceChildren(node("option", { value: "" }, "اختر الخدمة المطلوبة"));
        result.data.forEach((item) => serviceCode.append(node("option", { value: item.id }, item.title_ar || item.id)));
      }
    }

    async function load() {
      const result = await root.EGIDApi.listMyProfessionalServiceRequests();
      list.replaceChildren();
      if (result.source !== "backend" || !Array.isArray(result.data)) {
        feedback.textContent = result.error
          ? "تعذر تحميل الطلبات من الخادم: " + result.error
          : "القائمة غير متاحة في الوضع التجريبي. فعّل ميزة الخدمات بعد تجهيز جلسة Frappe وصلاحيات المستثمر.";
        return;
      }
      feedback.textContent = result.data.length
        ? "طلباتك المسجلة: " + result.data.length
        : "لا توجد طلبات خدمات مهنية مسجلة حتى الآن.";
      result.data.forEach((request) => {
        const card = node("article", { style: "padding:10px;border:1px solid var(--border,#667085);border-radius:9px" });
        card.append(node("strong", {}, String(request.name || "طلب خدمة") + " · " + String(request.request_status || "غير محدد")));
        card.append(node("p", { style: "font-size:12px;color:var(--text-muted);margin:5px 0 0" },
          [request.service_title || request.service_code || request.service_category, request.description].filter(Boolean).join(" — ") || "لا يوجد وصف إضافي."));
        list.append(card);
      });
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (!serviceCode.value) {
        feedback.textContent = "اختر الخدمة المطلوبة أولاً.";
        serviceCode.focus();
        return;
      }
      submit.disabled = true;
      feedback.textContent = "جارٍ إرسال الطلب إلى خادم EGID…";
      const result = await root.EGIDApi.createProfessionalServiceRequest({
        service_code: serviceCode.value,
        description: description.value.trim()
      });
      submit.disabled = false;
      if (result.source === "backend" && result.data?.name) {
        form.reset();
        feedback.textContent = "تم تسجيل طلب الخدمة برقم " + String(result.data.name) + ".";
        await load();
      } else {
        feedback.textContent = result.error
          ? "لم يتم تسجيل الطلب: " + result.error
          : "لم يتم إرسال الطلب. تحقق من اتصال Frappe وتسجيل الدخول بحساب مستثمر.";
      }
    });

    loadCatalog();
    load();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init, { once: true });
  else init();
})(window);
