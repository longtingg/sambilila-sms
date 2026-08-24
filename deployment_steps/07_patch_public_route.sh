#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
TARGET="$PROJECT_DIR/sambilila_core/urls.py"
BACKUP_DIR="$PROJECT_DIR/.sambilila-backups/sambilila_core_urls.py-$(date +%Y%m%d-%H%M%S)-$$"
BACKUP_TARGET="$BACKUP_DIR/sambilila_core/urls.py"

if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "ERROR: Missing project directory: $PROJECT_DIR" >&2
    exit 1
fi
mkdir -p "$(dirname "$TARGET")" "$(dirname "$BACKUP_TARGET")"
if [[ -e "$TARGET" ]]; then
    cp -a "$TARGET" "$BACKUP_TARGET"
    echo "Backed up sambilila_core/urls.py to $BACKUP_TARGET"
fi

python3 - "$TARGET" <<'PY'
from pathlib import Path
import base64
import sys

path = Path(sys.argv[1])
text = path.read_text()
marker = base64.b64decode("YXBpL3B1YmxpYy1uZXdzLw==").decode("utf-8")
old = base64.b64decode("ICAgIHBhdGgoJycsIGNvcmVfdmlld3MuaG9tZV9yZWRpcmVjdCwgbmFtZT0naG9tZScpLA==").decode("utf-8")
new = base64.b64decode("ICAgIHBhdGgoJycsIGNvcmVfdmlld3MuaG9tZV9yZWRpcmVjdCwgbmFtZT0naG9tZScpLAogICAgcGF0aCgnYXBpL3B1YmxpYy1uZXdzLycsIHB1YmxpY192aWV3cy5wdWJsaWNfbmV3cywgbmFtZT0ncHVibGljX25ld3MnKSw=").decode("utf-8")

if marker in text:
    print("Already installed; no change made.")
    raise SystemExit(0)
if old not in text:
    raise SystemExit("ERROR: Expected original content was not found; no change made.")
path.write_text(text.replace(old, new, 1))
print("Patched safely.")
PY
printf 'Backup directory: %s\n' "$BACKUP_DIR"
