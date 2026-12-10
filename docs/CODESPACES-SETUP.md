# EGID3 — GitHub Codespaces Development Setup

This setup prepares a disposable development workspace for the EGID3 repository.
It does not create a production environment and does not contain production data,
credentials, or secrets.

## Target branch

`codex/egid3-phase3-foundation`

## Runtime baseline

- Ubuntu 24.04 devcontainer
- Python 3.14
- Node.js 24
- Docker-in-Docker for local database services
- Frappe Bench CLI installed by the post-create script
- MariaDB 11.8 for the Frappe site database

The Python and Node versions match the repository's declared runtime baseline.
The database image is pinned to the MariaDB 11.8 series.

## Create the Codespace

1. Open the EGID3 repository on GitHub.
2. Select branch `codex/egid3-phase3-foundation`.
3. Choose **Code → Codespaces → Create codespace on codex/egid3-phase3-foundation**.
4. Wait for the devcontainer to finish. The post-create script installs the Bench CLI.
5. In the Codespaces terminal, verify:

```bash
python --version
node --version
bench --version
docker --version
```

## Start MariaDB for disposable local testing

Use a throwaway database password. Do not reuse any personal or production password.

```bash
docker volume create egid3-mariadb-data
docker run -d --name egid3-mariadb \
  --restart unless-stopped \
  -p 3306:3306 \
  -e MARIADB_ROOT_PASSWORD=egid_dev_only_change_me \
  -e MARIADB_AUTO_UPGRADE=1 \
  -v egid3-mariadb-data:/var/lib/mysql \
  mariadb:11.8
```

Wait until MariaDB is ready:

```bash
until docker exec egid3-mariadb mariadb-admin ping -uroot -pegid_dev_only_change_me --silent; do
  sleep 2
done
```

## Initialize Frappe and ERPNext

Run these commands from the repository workspace. They create a separate Bench directory and do not modify the EGID source checkout.

```bash
bench init --frappe-branch version-16 ~/frappe-bench
cd ~/frappe-bench
bench get-app --branch version-16 erpnext
bench get-app --branch codex/egid3-phase3-foundation https://github.com/ktg2f7f8f5-boop/EGID3.git
```

Create a disposable test site:

```bash
bench new-site egid-test.local \
  --db-root-username root \
  --db-root-password egid_dev_only_change_me
bench --site egid-test.local install-app erpnext
bench --site egid-test.local install-app egid
```

Start the development processes:

```bash
bench start
```

Open the forwarded port **8000** in the Codespaces Ports panel.

## Important compatibility gate

The repository currently declares Python `>=3.14,<3.15`. The Frappe/ERPNext
version pins and the complete dependency set must be validated inside this
Codespace before treating the environment as reproducible. In particular,
verify the selected Frappe v16 and ERPNext v16 commits against Python 3.14 and
the EGID app dependencies. Do not silently lower the Python version to make an
installation pass.

The Docker-in-Docker feature and ARM/x86 runtime availability depend on the
Codespaces host assigned by GitHub. This configuration is a development
starting point, not evidence that a full installation or test suite has passed.

## Cleanup

To stop and remove the disposable database container:

```bash
docker rm -f egid3-mariadb
```

To remove its test data permanently:

```bash
docker volume rm egid3-mariadb-data
```

Never place real investor data, production credentials, API tokens, or private
keys in this development Codespace.
