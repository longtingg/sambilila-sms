#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
BASE_TEMPLATE="$PROJECT_DIR/templates/base.html"
STYLE_FILE="$PROJECT_DIR/static/css/public-refinements.css"
BACKUP_DIR="$PROJECT_DIR/.sambilila-backups/header-footer-layout-$(date +%Y%m%d-%H%M%S)-$$"

if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "ERROR: Missing project directory: $PROJECT_DIR" >&2
    exit 1
fi
if [[ ! -f "$BASE_TEMPLATE" ]]; then
    echo "ERROR: Missing $BASE_TEMPLATE" >&2
    exit 1
fi

mkdir -p "$BACKUP_DIR/templates" "$BACKUP_DIR/static/css"
cp -a "$BASE_TEMPLATE" "$BACKUP_DIR/templates/base.html"
if [[ -f "$STYLE_FILE" ]]; then
    cp -a "$STYLE_FILE" "$BACKUP_DIR/static/css/public-refinements.css"
fi

cat > "$STYLE_FILE" <<'CSS'
/* Final public-shell overrides: loaded after custom.css for deterministic precedence. */
.public-topbar { gap: 30px; }
.public-nav { display: flex; flex: 0 0 auto; align-items: center; gap: 40px !important; margin-left: auto; margin-right: 34px !important; }
.public-nav a:not(.btn) { display: inline-block; white-space: nowrap; font-size: 13px; }
.public-nav .btn { display: inline-flex; align-items: center; justify-content: center; min-width: 92px; margin-left: 12px !important; padding: 9px 20px; }
.public-footer-main { align-items: flex-start; }
.public-footer-links { display: grid !important; grid-template-columns: minmax(0, 1fr); gap: 12px !important; min-width: min(100%, 380px); }
.public-footer-links .footer-label { display: block; margin-bottom: 4px; }
.public-footer-links a { display: block !important; width: fit-content; color: var(--plum-950) !important; font-size: 14px !important; font-weight: 700; line-height: 1.4; }
.public-footer-bottom { font-size: 12px; }
@media (max-width: 767px) {
    .public-topbar { gap: 16px; }
    .public-nav { gap: 18px !important; margin-right: 0 !important; }
    .public-nav .btn { min-width: 84px; margin-left: 4px !important; padding-inline: 15px; }
    .public-footer-links { min-width: 0; }
    .public-footer-links a { font-size: 14px !important; }
}
CSS

if ! grep -q "public-refinements.css" "$BASE_TEMPLATE"; then
    python3 - "$BASE_TEMPLATE" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
text = path.read_text()
needle = "    <link href=\"{% static 'css/custom.css' %}\" rel=\"stylesheet\">"
replacement = needle + "\n    <link href=\"{% static 'css/public-refinements.css' %}\" rel=\"stylesheet\">"
if needle not in text:
    raise SystemExit('ERROR: Could not find custom.css link in base.html; no template change made.')
path.write_text(text.replace(needle, replacement, 1))
print('Linked public-refinements.css after custom.css.')
PY
else
    echo "public-refinements.css is already linked; kept existing link."
fi

printf 'Header and footer layout patch installed.\n'
printf 'Backup created at: %s\n' "$BACKUP_DIR"
printf '%s\n' 'Run collectstatic, reload PythonAnywhere, and hard-refresh the browser.'
