(function () {
  "use strict";
  if (window.__EGID_OPPORTUNITY_GIS_V1) return;
  window.__EGID_OPPORTUNITY_GIS_V1 = true;

  const SVG_NS = "http://www.w3.org/2000/svg";
  const SURVEY_KEYS = ["P1", "P2", "P3", "P4"];

  function getAssets() {
    try {
      if (typeof state !== "undefined" && Array.isArray(state.assets) && state.assets.length) return state.assets;
      if (typeof DEFAULT_ASSETS !== "undefined" && Array.isArray(DEFAULT_ASSETS)) return DEFAULT_ASSETS;
    } catch (_) {}
    return [];
  }

  function getAsset(id) {
    return getAssets().find(function (item) { return item && String(item.id) === String(id); }) || null;
  }

  function getCenter(asset) {
    const pair = String(asset && asset.coords || "").split(",").map(Number);
    if (pair.length === 2 && Number.isFinite(pair[0]) && Number.isFinite(pair[1]) && Math.abs(pair[0]) <= 90 && Math.abs(pair[1]) <= 180) {
      const verified = asset.coordinateStatus === "Verified" &&
      ["EGID field survey", "Official GIS reference"].includes(asset.coordinateSource);
    return { lat: pair[0], lng: pair[1], verified: verified, source: asset.coordinateSource || "Unverified reference pin" };
    }
    return null;
  }

  function parseSurvey(asset) {
    if (!asset || !asset.surveyCoords) return [];
    return SURVEY_KEYS.map(function (key) {
      const raw = String(asset.surveyCoords[key] || "");
      const match = raw.match(/([0-9]+(?:\.[0-9]+)?)E\s*\/\s*([0-9]+(?:\.[0-9]+)?)N\s*\(\s*(-?[0-9]+(?:\.[0-9]+)?)\s*,\s*(-?[0-9]+(?:\.[0-9]+)?)\s*\)/i);
      if (!match) return null;
      return { key: key, e: Number(match[1]), n: Number(match[2]), lat: Number(match[3]), lng: Number(match[4]) };
    }).filter(Boolean);
  }

  function distanceMeters(a, b) {
    const rad = Math.PI / 180;
    const p1 = a.lat * rad, p2 = b.lat * rad;
    const dp = (b.lat - a.lat) * rad, dl = (b.lng - a.lng) * rad;
    const h = Math.sin(dp / 2) ** 2 + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) ** 2;
    return 6371008.8 * 2 * Math.atan2(Math.sqrt(h), Math.sqrt(1 - h));
  }

  function localArea(points) {
    if (points.length < 3) return null;
    const e0 = points[0].e, n0 = points[0].n;
    let sum = 0;
    for (let i = 0; i < points.length; i++) {
      const j = (i + 1) % points.length;
      sum += (points[i].e - e0) * (points[j].n - n0) - (points[j].e - e0) * (points[i].n - n0);
    }
    return Math.abs(sum) / 2;
  }

  function node(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;
    return el;
  }

  function svgNode(tag, attrs) {
    const el = document.createElementNS(SVG_NS, tag);
    Object.keys(attrs || {}).forEach(function (key) { el.setAttribute(key, String(attrs[key])); });
    return el;
  }

  function makeSurveyDrawing(points, verified) {
    const svg = svgNode("svg", { viewBox: "0 0 380 280", role: "img", "aria-label": "مخطط حدود القطعة من إحداثيات P1 إلى P4", style: "width:100%;height:auto;display:block;background:var(--bg-soft);border-radius:10px" });
    const grid = svgNode("path", { d: "M20 20H360 M20 60H360 M20 100H360 M20 140H360 M20 180H360 M20 220H360 M20 260H360 M20 20V260 M60 20V260 M100 20V260 M140 20V260 M180 20V260 M220 20V260 M260 20V260 M300 20V260 M340 20V260", stroke: "currentColor", "stroke-opacity": ".10", "stroke-width": "1", fill: "none" });
    svg.appendChild(grid);
    const minX = Math.min.apply(null, points.map(p => p.lng)), maxX = Math.max.apply(null, points.map(p => p.lng));
    const minY = Math.min.apply(null, points.map(p => p.lat)), maxY = Math.max.apply(null, points.map(p => p.lat));
    const dx = Math.max(maxX - minX, 1e-9), dy = Math.max(maxY - minY, 1e-9);
    const scale = Math.min(290 / dx, 190 / dy);
    const width = dx * scale, height = dy * scale;
    const ox = (380 - width) / 2, oy = (280 - height) / 2;
    const xy = points.map(p => ({ x: ox + (p.lng - minX) * scale, y: 280 - oy - (p.lat - minY) * scale }));
    const polygon = svgNode("polygon", { points: xy.map(p => p.x.toFixed(1) + "," + p.y.toFixed(1)).join(" "), fill: "#C9A85B", "fill-opacity": verified ? ".20" : ".06", stroke: "#C9A85B", "stroke-width": "3", "stroke-linejoin": "round", "stroke-dasharray": verified ? "" : "6 5" });
    svg.appendChild(polygon);
    points.forEach(function (p, i) {
      const q = xy[i];
      svg.appendChild(svgNode("circle", { cx: q.x, cy: q.y, r: "5", fill: "#16A36A", stroke: "#fff", "stroke-width": "1.5" }));
      const label = svgNode("text", { x: q.x + (q.x > 300 ? -10 : 10), y: q.y + (q.y < 45 ? 18 : -9), fill: "currentColor", "font-size": "12", "font-weight": "700", "text-anchor": q.x > 300 ? "end" : "start" });
      label.textContent = p.key;
      svg.appendChild(label);
    });
    const caption = svgNode("text", { x: "190", y: "270", fill: "currentColor", "fill-opacity": ".72", "font-size": "10", "text-anchor": "middle" });
    caption.textContent = verified ? "رسم من حدود راجعتها EGID — راجع مستند الرفع" : "رسم توضيحي من إحداثيات مرجعية غير معتمدة";
    svg.appendChild(caption);
    return svg;
  }

  function mapPanel(asset) {
    const section = node("section", "card egid-opportunity-location");
    section.style.cssText = "margin:12px 0;padding:12px;border:1px solid var(--accent-dim);background:var(--bg-card);";
    section.appendChild(node("div", "card-title", "🗺️ موقع الفرصة والخرائط والأبعاد"));
    const center = getCenter(asset);
    const mapQuery = center ? center.lat + "," + center.lng : [asset.zone, asset.city, asset.gov, "Egypt"].filter(Boolean).join(" ");
    const googleUrl = "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(mapQuery);
    const osmUrl = center
      ? "https://www.openstreetmap.org/?mlat=" + center.lat + "&mlon=" + center.lng + "#map=17/" + center.lat + "/" + center.lng
      : "https://www.openstreetmap.org/search?query=" + encodeURIComponent(mapQuery);

    const mapWrap = node("div");
    mapWrap.style.cssText = "overflow:hidden;border-radius:10px;border:1px solid var(--border);margin:8px 0;";
    const iframe = node("iframe");
    iframe.title = "خريطة موقع " + String(asset.name || "الفرصة");
    iframe.loading = "lazy";
    iframe.referrerPolicy = "no-referrer-when-downgrade";
    iframe.style.cssText = "display:block;width:100%;height:230px;border:0;background:var(--bg-soft);";
    iframe.src = "https://maps.google.com/maps?q=" + encodeURIComponent(mapQuery) + "&z=16&output=embed";
    mapWrap.appendChild(iframe);
    section.appendChild(mapWrap);

    const links = node("div");
    links.style.cssText = "display:flex;gap:8px;flex-wrap:wrap;margin:8px 0;";
    const g = node("a", "btn-sm primary", "📍 فتح في Google Maps");
    g.href = googleUrl; g.target = "_blank"; g.rel = "noopener noreferrer";
    const o = node("a", "btn-sm", "🗺️ فتح في OpenStreetMap");
    o.href = osmUrl; o.target = "_blank"; o.rel = "noopener noreferrer";
    links.append(g, o);
    if (center) {
      const coords = node("span", center.verified ? "tag tag-ok" : "tag tag-run",
        (center.verified ? "WGS84 معتمد: " : "إحداثيات مرجعية غير معتمدة: ") + center.lat.toFixed(7) + ", " + center.lng.toFixed(7));
      links.appendChild(coords);
    } else {
      links.appendChild(node("span", "tag tag-run", "الإحداثيات الدقيقة غير متاحة لهذا السجل"));
    }
    section.appendChild(links);

    const points = parseSurvey(asset);
    if (points.length === 4) {
      section.appendChild(node("div", "card-title", "📐 بيانات الحدود P1–P4 — قيد التحقق"));
      section.appendChild(makeSurveyDrawing(points, asset.surveyCoordinatesStatus === "Verified"));
      const tableWrap = node("div");
      tableWrap.style.cssText = "overflow-x:auto;margin-top:8px;";
      const table = node("table", "egid-tbl");
      const thead = document.createElement("thead");
      const hr = document.createElement("tr");
      ["النقطة","Easting المحلي","Northing المحلي","Latitude","Longitude"].forEach(function (label) { hr.appendChild(node("th", "", label)); });
      thead.appendChild(hr); table.appendChild(thead);
      const tbody = document.createElement("tbody");
      points.forEach(function (p) {
        const tr = document.createElement("tr");
        [p.key, p.e.toFixed(3), p.n.toFixed(3), p.lat.toFixed(7), p.lng.toFixed(7)].forEach(function (v) { tr.appendChild(node("td", "", v)); });
        tbody.appendChild(tr);
      });
      table.appendChild(tbody); tableWrap.appendChild(table); section.appendChild(tableWrap);

      const dimensions = node("div");
      dimensions.style.cssText = "overflow-x:auto;margin-top:8px;";
      const dimTable = node("table", "egid-tbl");
      const dh = document.createElement("thead"), dhr = document.createElement("tr");
      ["الضلع","الطول التقريبي من الإحداثيات المسجلة"].forEach(function (v) { dhr.appendChild(node("th", "", v)); });
      dh.appendChild(dhr); dimTable.appendChild(dh);
      const db = document.createElement("tbody");
      let perimeter = 0;
      points.forEach(function (p, i) {
        const next = points[(i + 1) % points.length];
        const length = distanceMeters(p, next);
        perimeter += length;
        const tr = document.createElement("tr");
        tr.appendChild(node("td", "", p.key + " – " + next.key));
        tr.appendChild(node("td", "", length.toFixed(2) + " م تقريبياً"));
        db.appendChild(tr);
      });
      dimTable.appendChild(db); dimensions.appendChild(dimTable); section.appendChild(dimensions);

      const computedArea = asset.surveyUnits === "m" ? localArea(points) : null;
      const recordedArea = Number(String(asset.area || "").replace(/[^\d.]/g, ""));
      const stats = node("div");
      stats.style.cssText = "display:flex;gap:8px;flex-wrap:wrap;margin-top:8px;";
      stats.appendChild(node("span", "tag tag-run", "محيط تقريبي من الإحداثيات المرجعية: " + perimeter.toFixed(2) + " م"));
      if (computedArea !== null) stats.appendChild(node("span", "tag tag-run", "المساحة من الإحداثيات المحلية: " + computedArea.toFixed(2) + " م² (وحدات المتر مؤكدة)"));
      if (Number.isFinite(recordedArea) && recordedArea > 0) {
        if (computedArea !== null) {
          const delta = Math.abs(computedArea - recordedArea);
          const pct = delta / recordedArea * 100;
          stats.appendChild(node("span", "tag tag-run", "المساحة المرجعية المسجلة: " + recordedArea.toLocaleString("en-US") + " م² · فرق حسابي " + delta.toFixed(2) + " م² (" + pct.toFixed(2) + "%) — غير معتمد"));
        } else {
          stats.appendChild(node("span", "tag tag-run", "المساحة المرجعية المسجلة: " + recordedArea.toLocaleString("en-US") + " م² — وحدات CAD غير مؤكدة؛ لم تُحسب مساحة محلية."));
        }
      }
      section.appendChild(stats);
      section.appendChild(node("p", "gold-note", "تنبيه: هذا رسم استرشادي من إحداثيات مرجعية مقدمة. الإحداثيات ونظام الرسم ووحدات CAD غير معتمدة هنا؛ لا تُستخدم الأبعاد كقياس تعاقدي أو كحدود منشورة قبل مراجعة أصل الرفع المساحي وملف CAD."));
      if (asset.boundaries) section.appendChild(node("p", "gold-note", "الأطوال الوصفية المرجعية المسجلة (غير معتمدة): " + String(asset.boundaries)));
    } else {
      section.appendChild(node("p", "gold-note", "لا تتوفر لهذا الأصل حالياً نقاط حدود P1–P4 كافية لرسم مضلع أو حساب أطوال دقيقة. يظهر موقعه فقط، وتظل الأبعاد: " + String(asset.area || "غير متاحة") + " — يلزم إرفاق/اعتماد الرفع المساحي."));
    }
    return section;
  }

  function addCardMapLinks() {
    const grid = document.getElementById("market-grid");
    if (!grid) return;
    grid.querySelectorAll(".opp").forEach(function (card) {
      if (card.querySelector(".egid-card-map-link")) return;
      const match = String(card.getAttribute("onclick") || "").match(/openAssetModal\(['"]([^'"]+)['"]\)/);
      if (!match) return;
      const asset = getAsset(match[1]);
      if (!asset) return;
      const center = getCenter(asset);
      const query = center ? center.lat + "," + center.lng : [asset.zone, asset.city, asset.gov, "Egypt"].filter(Boolean).join(" ");
      const link = node("a", "btn-sm egid-card-map-link", "📍 موقع مرجعي / خريطة");
      link.href = "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(query);
      link.target = "_blank"; link.rel = "noopener noreferrer";
      link.style.cssText = "display:inline-flex;margin-top:8px;";
      link.addEventListener("click", function (event) { event.stopPropagation(); });
      card.appendChild(link);
    });
  }

  function install() {
    if (typeof window.renderMarket === "function" && !window.renderMarket.__egidGisWrapped) {
      const originalRenderMarket = window.renderMarket;
      const wrappedRenderMarket = function () {
        const result = originalRenderMarket.apply(this, arguments);
        if (typeof requestAnimationFrame === "function") requestAnimationFrame(addCardMapLinks);
        else setTimeout(addCardMapLinks, 0);
        return result;
      };
      wrappedRenderMarket.__egidGisWrapped = true;
      window.renderMarket = wrappedRenderMarket;
    }

    if (typeof window.openAssetModal === "function" && !window.openAssetModal.__egidGisWrapped) {
      const originalOpenAssetModal = window.openAssetModal;
      const wrappedOpenAssetModal = function (id) {
        const result = originalOpenAssetModal.apply(this, arguments);
        setTimeout(function () {
          const asset = getAsset(id);
          const body = document.getElementById("full-detail-body");
          if (!asset || !body) return;
          const existing = body.querySelector(".egid-opportunity-location");
          if (existing) existing.remove();
          body.insertBefore(mapPanel(asset), body.firstChild);
        }, 0);
        return result;
      };
      wrappedOpenAssetModal.__egidGisWrapped = true;
      window.openAssetModal = wrappedOpenAssetModal;
    }

    addCardMapLinks();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", install, { once: true });
  else install();
})();