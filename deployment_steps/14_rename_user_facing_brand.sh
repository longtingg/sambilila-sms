#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
BACKUP_DIR="$PROJECT_DIR/.sambilila-backups/brand-$(date +%Y%m%d-%H%M%S)-$$"

if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "ERROR: Missing project directory: $PROJECT_DIR" >&2
    exit 1
fi

mkdir -p "$BACKUP_DIR"

python3 - "$PROJECT_DIR" "$BACKUP_DIR" <<'PY'
from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1])
backup = Path(sys.argv[2])
text_suffixes = {'.html', '.py', '.js', '.css', '.md', '.txt'}
replacements = (
    ('Sambilila School Management System', 'Sambilila Core'),
    ('Sambilila Academy', 'Sambilila Core'),
    ('sambilila academy', 'sambilila core'),
    ('Sambilila-Academy', 'Sambilila-Core'),
    ('Sambilila SMS', 'Sambilila Core'),
)
changed = []

for path in root.rglob('*'):
    if not path.is_file() or path.suffix.lower() not in text_suffixes:
        continue
    if any(part in {'.git', '.sambilila-backups', 'staticfiles'} for part in path.parts):
        continue
    try:
        original = path.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        continue
    updated = original
    for old, new in replacements:
        updated = updated.replace(old, new)
    if updated == original:
        continue
    backup_path = backup / path.relative_to(root)
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup_path)
    path.write_text(updated, encoding='utf-8')
    changed.append(str(path.relative_to(root)))

print(f'Updated {len(changed)} file(s) to the Sambilila Core brand.')
for item in changed:
    print(item)
print(f'Backup: {backup}')
PY

printf '\nBrand update complete.\n'
printf '%s\n' 'This script does not change Python module names, database tables, URLs, .env, db.sqlite3, media, or WSGI settings.'
printf '%s\n' 'Run collectstatic, check --deploy, and reload the PythonAnywhere Web app.'
