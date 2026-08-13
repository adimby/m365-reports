#!/usr/bin/env bash
# Idempotent dependency setup for m365-reports.
# Creates a project virtualenv and installs the package (with dev extras).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"

# Ensure the stdlib venv module is available (missing from some base images).
if ! "$PYTHON" -c "import ensurepip" >/dev/null 2>&1; then
  echo "Installing python3-venv ..."
  PYVER="$("$PYTHON" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
  if command -v sudo >/dev/null 2>&1; then
    sudo apt-get update -qq
    sudo apt-get install -y --no-install-recommends "python${PYVER}-venv"
  else
    apt-get update -qq
    apt-get install -y --no-install-recommends "python${PYVER}-venv"
  fi
fi

if [ ! -f ".venv/bin/activate" ]; then
  echo "Creating virtualenv at .venv ..."
  rm -rf .venv
  "$PYTHON" -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"

echo "Install complete. Activate with: source .venv/bin/activate"
