#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
TARGET="$PROJECT_DIR/static/css/custom.css"
BACKUP_DIR="$PROJECT_DIR/.sambilila-backups/public-custom-css-$(date +%Y%m%d-%H%M%S)-$$"
BACKUP_TARGET="$BACKUP_DIR/static/css/custom.css"

if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "ERROR: Missing project directory: $PROJECT_DIR" >&2
    exit 1
fi
if [[ ! -f "$TARGET" ]]; then
    echo "ERROR: Missing $TARGET" >&2
    exit 1
fi

if grep -q "Public navigation and footer readability refinement" "$TARGET"; then
    echo "Header/footer refinement is already installed; no change made."
    exit 0
fi

mkdir -p "$(dirname "$BACKUP_TARGET")"
cp -a "$TARGET" "$BACKUP_TARGET"
cat >> "$TARGET" <<'CSS'

/* Public navigation and footer readability refinement. */
.public-nav { gap: 32px; margin-right: 30px; }
.public-nav a:not(.btn) { white-space: nowrap; }
.public-nav .btn { margin-left: 8px; padding-left: 19px; padding-right: 19px; }
.public-footer-main { align-items: start; }
.public-footer-links { display: grid; grid-template-columns: minmax(0, 1fr); justify-content: start; gap: 10px; min-width: min(100%, 360px); }
.public-footer-links .footer-label { margin-bottom: 2px; text-align: left; }
.public-footer-links a { display: block; width: fit-content; color: var(--plum-950); font-size: 13px; font-weight: 600; line-height: 1.35; text-decoration-thickness: 1px; }
.public-footer-bottom { font-size: 12px; }
@media (max-width: 767px) { .public-nav { gap: 15px; margin-right: 0; }.public-nav .btn { margin-left: 4px; }.public-footer-links { min-width: 0; }.public-footer-links a { font-size: 13px; } }
CSS

printf 'Header/footer refinement installed in %s\n' "$TARGET"
printf 'Backup created at %s\n' "$BACKUP_TARGET"
printf '%s\n' 'Run collectstatic and reload the PythonAnywhere Web app.'
