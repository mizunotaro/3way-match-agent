#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
RUNTIME_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
ENV_FILE="$RUNTIME_ROOT/.env"

if [ -f "$ENV_FILE" ]; then
  set -a
  # shellcheck disable=SC1090
  . "$ENV_FILE"
  set +a
fi

: "${KINTONE_BASE_URL:?KINTONE_BASE_URL must be set in environment or .env}"
: "${KINTONE_USERNAME:?KINTONE_USERNAME must be set in environment or .env}"
: "${KINTONE_PASSWORD:?KINTONE_PASSWORD must be set in environment or .env}"

if command -v kintone-mcp-server >/dev/null 2>&1; then
  exec kintone-mcp-server \
    --base-url "$KINTONE_BASE_URL" \
    --username "$KINTONE_USERNAME" \
    --password "$KINTONE_PASSWORD"
fi

if ! command -v npx >/dev/null 2>&1; then
  echo "[ERROR] kintone-mcp-server or npx is required. Install @kintone/mcp-server or Node.js/npm first." >&2
  exit 1
fi

exec npx -y @kintone/mcp-server \
  --base-url "$KINTONE_BASE_URL" \
  --username "$KINTONE_USERNAME" \
  --password "$KINTONE_PASSWORD"
