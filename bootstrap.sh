#!/usr/bin/env bash
set -euo pipefail

# путь к скрипту, чтобы из любой папки запускалось
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 не найден, поставь 3.12+" >&2
  exit 1
fi

exec python3 "$SCRIPT_DIR/scripts/bootstrap.py" "$@"