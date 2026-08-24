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
marker = base64.b64decode("RXhwbG9yZSBaYW1iaWHigJlzIGVkdWNhdGlvbiBzdG9yeQ==").decode("utf-8")
old = base64.b64decode("PGZvb3RlciBjbGFzcz0icHVibGljLWZvb3RlciI+wqkgMjAyNiBTYW1iaWxpbGEgQWNhZGVteSDCtyBNYWRlIGZvciB0aGUgcGVvcGxlIHdobyBtYWtlIHNjaG9vbCBoYXBwZW4uPC9mb290ZXI+").decode("utf-8")
new = base64.b64decode("PGZvb3RlciBjbGFzcz0icHVibGljLWZvb3RlciI+PGRpdiBjbGFzcz0icHVibGljLWZvb3Rlci1tYWluIj48ZGl2PjxzdHJvbmc+U2FtYmlsaWxhIEFjYWRlbXk8L3N0cm9uZz48c3Bhbj5MZWFybmluZywgbWFkZSB2aXNpYmxlLjwvc3Bhbj48L2Rpdj48ZGl2IGNsYXNzPSJwdWJsaWMtZm9vdGVyLWxpbmtzIj48c3BhbiBjbGFzcz0iZm9vdGVyLWxhYmVsIj5FeHBsb3JlIFphbWJpYeKAmXMgZWR1Y2F0aW9uIHN0b3J5PC9zcGFuPjxhIGhyZWY9Imh0dHBzOi8vZW4ud2lraXBlZGlhLm9yZy93aWtpL0VkdWNhdGlvbl9pbl9aYW1iaWEiIHRhcmdldD0iX2JsYW5rIiByZWw9Im5vb3BlbmVyIG5vcmVmZXJyZXIiPkVkdWNhdGlvbiBpbiBaYW1iaWE8L2E+PGEgaHJlZj0iaHR0cHM6Ly9lbi53aWtpcGVkaWEub3JnL3dpa2kvSGlzdG9yeV9vZl9aYW1iaWEiIHRhcmdldD0iX2JsYW5rIiByZWw9Im5vb3BlbmVyIG5vcmVmZXJyZXIiPkhpc3Rvcnkgb2YgWmFtYmlhPC9hPjxhIGhyZWY9Imh0dHBzOi8vZW4ud2lraXBlZGlhLm9yZy93aWtpL0hpc3Rvcnlfb2ZfZWR1Y2F0aW9uIiB0YXJnZXQ9Il9ibGFuayIgcmVsPSJub29wZW5lciBub3JlZmVycmVyIj5IaXN0b3J5IG9mIGVkdWNhdGlvbjwvYT48YSBocmVmPSJodHRwczovL3d3dy5lZHUuZ292LnptLyIgdGFyZ2V0PSJfYmxhbmsiIHJlbD0ibm9vcGVuZXIgbm9yZWZlcnJlciI+TWluaXN0cnkgb2YgRWR1Y2F0aW9uPC9hPjxhIGhyZWY9Imh0dHBzOi8vd3d3LnVuZXNjby5vcmcvZW4vY291bnRyaWVzL3ptIiB0YXJnZXQ9Il9ibGFuayIgcmVsPSJub29wZW5lciBub3JlZmVycmVyIj5VTkVTQ08gwrcgWmFtYmlhPC9hPjwvZGl2PjwvZGl2PjxkaXYgY2xhc3M9InB1YmxpYy1mb290ZXItYm90dG9tIj48c3Bhbj7CqSAyMDI2IFNhbWJpbGlsYSBBY2FkZW15PC9zcGFuPjxzcGFuPkVkdWNhdGlvbiBiZWxvbmdzIHRvIGV2ZXJ5b25lLjwvc3Bhbj48L2Rpdj48L2Zvb3Rlcj4=").decode("utf-8")

if marker in text:
    print("Already installed; no change made.")
    raise SystemExit(0)
if old not in text:
    raise SystemExit("ERROR: Expected original content was not found; no change made.")
path.write_text(text.replace(old, new, 1))
print("Patched safely.")
PY
printf 'Backup directory: %s\n' "$BACKUP_DIR"
