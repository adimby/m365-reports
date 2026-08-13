#!/usr/bin/env bash
# Generate the sample audit report and serve it over HTTP so it can be
# previewed in a browser. Long-running foreground process (used as a terminal).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PORT="${PORT:-8000}"

if [ -d ".venv" ]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

# Generate a fresh sample report so there is always something to preview.
python -m m365_reports.cli --source sample --output reports || true

echo "Serving reports/ at http://localhost:${PORT}/report.html"
exec python -m http.server "$PORT" --directory reports
