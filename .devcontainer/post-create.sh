#!/usr/bin/env bash
set -euo pipefail

echo "Checking EGID3 Codespaces toolchain..."
python --version
node --version
npm --version
docker --version

if ! command -v pipx >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y pipx
  pipx ensurepath
  export PATH="$HOME/.local/bin:$PATH"
fi

if ! command -v bench >/dev/null 2>&1; then
  pipx install frappe-bench
fi

echo
echo "Toolchain ready."
echo "Next: follow docs/CODESPACES-SETUP.md to start MariaDB and create the Frappe bench/site."
