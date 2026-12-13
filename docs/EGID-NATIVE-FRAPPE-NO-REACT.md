# EGID Native Frappe Frontend Decision — No React

**Status:** Binding engineering decision for the EGID3 Frappe implementation.
**Base:** `codex/egid3-phase3-foundation`
**Working branch:** `codex/egid-native-frappe-no-react`
**Scope:** Frontend and application integration for EGID on Frappe v16 / ERPNext v16.

## 1. Decision

React, React DOM, JSX, React-based routers, React component frameworks, and a React build pipeline are excluded from the EGID implementation. Do not introduce a parallel React application, migration, dependency, or frontend rewrite.

The implementation is a Frappe-native application with a lightweight browser frontend using:

- Semantic HTML5 templates and Frappe Website/Jinja rendering where server rendering is appropriate.
- Plain CSS, preserving the approved EGID design system and responsive behavior.
- Vanilla JavaScript (ES modules or scoped scripts) for interaction and API integration.
- Frappe session authentication, CSRF handling, whitelisted Python APIs, DocTypes, roles, permissions, and workflows.
- Frappe Desk for authorized internal administration where it is appropriate; the customer-facing EGID portal remains a controlled, branded EGID experience.

## 2. Existing assets to preserve

The current EGID3 branch already contains a substantial non-React foundation:

- Root `index.html`: approved EGID V4 interface source.
- `styles.css`: existing presentation layer.
- `frontend/egid-api-adapter.js`: browser-to-backend adapter.
- `frontend/egid-v4-frappe-bridge.js`: Frappe connection/status bridge.
- Python Frappe application `egid`, its DocTypes, APIs, permissions, hooks, and tests.

These are the starting point. Preserve the existing user-facing capabilities and visual identity. Do not replace the interface merely to change framework. Any extraction into Frappe Website/Jinja templates must be incremental and behavior-preserving.

## 3. Target structure

- `egid/www/`: public/customer-facing Frappe routes and page controllers, using HTML/Jinja templates.
- `egid/templates/`: shared Jinja fragments and layout templates where needed.
- `egid/public/css/`: versioned EGID stylesheets.
- `egid/public/js/`: vanilla JavaScript modules, API adapter, and page-specific behavior.
- `egid/api/`: authenticated, validated server-side API methods.
- Existing domain packages and DocTypes remain the source of business logic and data.

Do not duplicate business rules in JavaScript. The browser may validate for usability, but the server owns identity, authorization, workflow transitions, calculations, and persistence.

## 4. Integration rules

1. Frappe is the application runtime and session authority.
2. ERPNext owns standard accounting and ERP records; EGID creates no financial document without the approved finance workflow.
3. A single authoritative record exists for each business entity.
4. Customer pages must distinguish backend-connected operation from demo mode; demo data must never imply successful server persistence.
5. Do not store passwords, API keys, session secrets, or CSRF tokens in localStorage.
6. Use Frappe CSRF protection for state-changing requests and enforce permissions in Python on every private endpoint.
7. Preserve Arabic RTL, English LTR, language switching, responsive mobile/tablet/desktop layouts, and light/dark themes.
8. Preserve the approved V4 interface; no broad redesign or feature removal without an explicit change request.

## 5. Prohibited changes

- Adding React, React DOM, JSX, Next.js, or a React-based UI framework.
- Introducing a second customer-facing application alongside the Frappe-native EGID portal.
- Rebuilding the approved interface from scratch.
- Moving authorization, ownership, workflow, or financial rules to client-side JavaScript.
- Claiming live persistence while the application is in demo/offline mode.

## 6. Required validation

- Static scan confirms no React/React DOM/JSX dependencies or runtime imports are introduced.
- Frappe installation, migrate, and route resolution pass on a disposable test site.
- Arabic/English RTL/LTR, mobile safe areas, desktop layout, theme switching, and navigation pass browser tests.
- API adapter tests cover connected, unauthorized, CSRF failure, server error, timeout, and demo fallback states.
- Backend tests verify session-derived ownership and role permissions; UI hiding is not accepted as authorization.
- Full investor, asset-owner, brokerage, service-request, and staff workflows pass on synthetic data.
- No production deployment until backup/restore, security, UAT, and release gates pass.

## 7. Immediate implementation order

1. Preserve and inventory the current V4 HTML/CSS/vanilla-JS interface.
2. Map each existing page and action to its Frappe route and API contract.
3. Complete missing DocTypes and server-side workflow/security tests before enabling the corresponding UI actions.
4. Mount the existing frontend assets through Frappe Website/Jinja incrementally.
5. Run installation and browser integration tests on a disposable Frappe v16 site.
6. Keep GIS/PostGIS compatibility as an isolated workstream so it does not block non-GIS modules.

This decision does not assert that Frappe has already been installed or that the application is production-ready. It establishes the implementation constraint and the path for the next engineering changes.
