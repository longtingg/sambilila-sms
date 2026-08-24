#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
TARGET="$PROJECT_DIR/static/css/public-home.css"
BACKUP_DIR="$PROJECT_DIR/.sambilila-backups/public-home-css-$(date +%Y%m%d-%H%M%S)-$$"
BACKUP_TARGET="$BACKUP_DIR/static/css/public-home.css"

if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "ERROR: Missing project directory: $PROJECT_DIR" >&2
    exit 1
fi
if [[ ! -f "$TARGET" ]]; then
    echo "ERROR: Missing $TARGET. Run installer step 03 first." >&2
    exit 1
fi

if grep -q "Keep the public page centered when asynchronous weather text changes size" "$TARGET"; then
    echo "Alignment fix is already installed; no change made."
    exit 0
fi

mkdir -p "$(dirname "$BACKUP_TARGET")"
cp -a "$TARGET" "$BACKUP_TARGET"
cat >> "$TARGET" <<'CSS'

/* Keep the public page centered when asynchronous weather text changes size. */
.public-main { width: 100%; min-width: 0; overflow-x: hidden; }
.home-page { min-width: 0; max-width: 100%; }
.home-weather-bar, .home-hero, .quote-stage, .news-strip, .home-three-up, .home-cta { min-width: 0; max-width: 100%; }
.weather-copy, .weather-copy > span:last-child, .news-viewport, .news-track { min-width: 0; }
.weather-copy strong, .weather-copy small { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.weather-note { max-width: 240px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
@media (max-width: 767px) { .weather-note { max-width: 130px; white-space: normal; } }
CSS

printf 'Alignment fix installed in %s\n' "$TARGET"
printf 'Backup created at %s\n' "$BACKUP_TARGET"
printf '%s\n' 'Run collectstatic, reload PythonAnywhere, and hard-refresh the home page.'
