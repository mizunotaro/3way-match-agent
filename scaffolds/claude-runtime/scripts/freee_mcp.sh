#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
RUNTIME_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
STATE_ROOT="$RUNTIME_ROOT/workspace/.state/freee-mcp"
mkdir -p "$STATE_ROOT/home" "$STATE_ROOT/xdg" "$STATE_ROOT/data"

export HOME="$STATE_ROOT/home"
export XDG_CONFIG_HOME="$STATE_ROOT/xdg"
export XDG_DATA_HOME="$STATE_ROOT/data"

if ! command -v npx >/dev/null 2>&1; then
  echo "[ERROR] npx is required to run freee-mcp. Install Node.js/npm first." >&2
  exit 1
fi

exec npx freee-mcp
