# P2 integration test execution record

**Status:** In progress — first attempt failed during Bench bootstrap; corrected attempt is pending.
**Target branch:** `codex/egid3-phase3-foundation`
**Release pins:** Frappe `v16.65.0`, ERPNext `v16.63.0`, Python `3.14.x`, MariaDB `11.8`.

## Attempt 1

- Workflow run: https://github.com/ktg2f7f8f5-boop/EGID3/actions/runs/48833523803
- Workflow commit: `23cf8ba319f34e29cc7b5e2329a8fc64be3db275`
- Runner: Ubuntu 24.04
- MariaDB service: `11.8.10`, initialized and reported ready.
- Python: `3.14.10`
- Node.js setup: completed.
- System prerequisite installation: completed.
- Bench CLI: `5.31.1` installed.
- Failure point: `bench init` aborted before cloning/pinning Frappe and before creating a Site.
- Root cause from job log: `redis-server: not found`; Bench's Redis configuration generator invokes `redis-server --version`.
- Consequently, ERPNext/EGID installation, database migrations, health checks, and permission checks were skipped. No live Frappe Site was created; P2 is not passed.

## Corrective change

The integration workflow now installs the Ubuntu `redis-server` package alongside the other Bench prerequisites before running `bench init`.

- Corrective commit: `6e3c786988183889dfa0656c270a8c8711df603c`
- Workflow file: `.github/workflows/frappe-integration-check.yml`
- The corrected workflow must complete Bench initialization, Site creation, ERPNext and EGID installation, two consecutive migrations, installed-app/version checks, and the EGID health method before P2 can be marked passed.

## Acceptance gate

P2 remains **not passed** until a successful run provides evidence for:
1. Bench initialized with the pinned Frappe release.
2. ERPNext and EGID installed on a disposable Site backed by MariaDB 11.8.
3. `bench migrate` succeeds twice consecutively.
4. Installed app/version inventory matches the recorded pins.
5. `egid.api.health.ping` executes successfully inside the Site.

This record intentionally distinguishes source-level CI success from a live Frappe/ERPNext installation. All data in this workflow is disposable and synthetic.
