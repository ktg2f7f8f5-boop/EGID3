# P1 setup runbook
Hosting remains undecided; environment is new; runtime surfaces are the investor portal plus Frappe Desk.

1. Pin compatible Frappe and ERPNext releases.
2. Provision a non-production Bench and Site.
3. Install ERPNext, then this EGID app.
4. Run migrations and smoke tests with synthetic data.
5. Configure domain, TLS, backups, monitoring, email and secrets independently.

```bash
bench init egid-bench --frappe-branch <supported-frappe-branch>
cd egid-bench
bench get-app erpnext --branch <compatible-erpnext-branch>
bench new-site <site-name>
bench --site <site-name> install-app erpnext
bench get-app https://github.com/ktg2f7f8f5-boop/EGID3.git --branch codex/egid-frappe-erpnext-p1
bench --site <site-name> install-app egid
bench --site <site-name> migrate
```

Do not run against production until versions, data region, backup/restore and access policies are approved.
