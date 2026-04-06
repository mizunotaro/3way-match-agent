#!/usr/bin/env bash
set -euo pipefail

if [ $# -ne 1 ]; then
  echo "Usage: $0 <destination-dir>" >&2
  exit 1
fi

SRC_DIR="$(cd "$(dirname "$0")/../scaffolds/claude-runtime" && pwd)"
DEST_DIR="$1"

mkdir -p "$DEST_DIR"
cp -R "$SRC_DIR"/. "$DEST_DIR"/

echo "[OK] copied runtime scaffold to: $DEST_DIR"
