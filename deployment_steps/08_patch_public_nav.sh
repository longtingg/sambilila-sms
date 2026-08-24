#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
TARGET="$PROJECT_DIR/templates/base.html"
BACKUP_DIR="$PROJECT_DIR/.sambilila-backups/templates_base.html-$(date +%Y%m%d-%H%M%S)-$$"
BACKUP_TARGET="$BACKUP_DIR/templates/base.html"

if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "ERROR: Missing project directory: $PROJECT_DIR" >&2
    exit 1
fi
mkdir -p "$(dirname "$TARGET")" "$(dirname "$BACKUP_TARGET")"
if [[ -e "$TARGET" ]]; then
    cp -a "$TARGET" "$BACKUP_TARGET"
    echo "Backed up templates/base.html to $BACKUP_TARGET"
fi

python3 - "$TARGET" <<'PY'
from pathlib import Path
import base64
import sys

path = Path(sys.argv[1])
text = path.read_text()
marker = base64.b64decode("YmxvY2sgcHVibGljX25hdg==").decode("utf-8")
old = base64.b64decode("PGRpdiBjbGFzcz0icHVibGljLXNoZWxsIj48ZGl2IGNsYXNzPSJwdWJsaWMtdG9wYmFyIj48YSBjbGFzcz0ic2lkZWJhci1icmFuZCIgaHJlZj0ieyUgdXJsICdob21lJyAlfSI+PHNwYW4gY2xhc3M9ImJyYW5kLW1hcmsiPlM8L3NwYW4+PHNwYW4+c2FtYmlsaWxhPHNwYW4gY2xhc3M9ImJyYW5kLWRvdCI+Ljwvc3Bhbj48L3NwYW4+PC9hPjxzcGFuIGNsYXNzPSJwdWJsaWMtbG9jYXRpb24iPlNjaG9vbCBtYW5hZ2VtZW50LCB3aXRoIGNhcmUuPC9zcGFuPjwvZGl2Pg==").decode("utf-8")
new = base64.b64decode("PGRpdiBjbGFzcz0icHVibGljLXNoZWxsIj48ZGl2IGNsYXNzPSJwdWJsaWMtdG9wYmFyIj48YSBjbGFzcz0ic2lkZWJhci1icmFuZCIgaHJlZj0ieyUgdXJsICdob21lJyAlfSI+PHNwYW4gY2xhc3M9ImJyYW5kLW1hcmsiPlM8L3NwYW4+PHNwYW4+c2FtYmlsaWxhPHNwYW4gY2xhc3M9ImJyYW5kLWRvdCI+Ljwvc3Bhbj48L3NwYW4+PC9hPjxuYXYgY2xhc3M9InB1YmxpYy1uYXYiIGFyaWEtbGFiZWw9IlB1YmxpYyBuYXZpZ2F0aW9uIj57JSBibG9jayBwdWJsaWNfbmF2ICV9eyUgZW5kYmxvY2sgJX08L25hdj48c3BhbiBjbGFzcz0icHVibGljLWxvY2F0aW9uIj5TY2hvb2wgbWFuYWdlbWVudCwgd2l0aCBjYXJlLjwvc3Bhbj48L2Rpdj4=").decode("utf-8")

if marker in text:
    print("Already installed; no change made.")
    raise SystemExit(0)
if old not in text:
    raise SystemExit("ERROR: Expected original content was not found; no change made.")
path.write_text(text.replace(old, new, 1))
print("Patched safely.")
PY
printf 'Backup directory: %s\n' "$BACKUP_DIR"
