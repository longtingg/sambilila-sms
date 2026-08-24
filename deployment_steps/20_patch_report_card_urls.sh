#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
TARGET="$PROJECT_DIR/grades/urls.py"
BACKUP_DIR="$PROJECT_DIR/.sambilila-backups/report-card-20_patch_report_card_urls-$(date +%Y%m%d-%H%M%S)-$$"
BACKUP_TARGET="$BACKUP_DIR/grades/urls.py"

if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "ERROR: Missing project directory: $PROJECT_DIR" >&2
    exit 1
fi

if [[ -f "$TARGET" ]] && grep -Fq 'report-card/<int:student_id>/send/<str:channel>' "$TARGET"; then
    echo "20_patch_report_card_urls.sh: already installed; no change made."
    exit 0
fi

mkdir -p "$(dirname "$BACKUP_TARGET")" "$(dirname "$TARGET")"
if [[ -f "$TARGET" ]]; then
    cp -a "$TARGET" "$BACKUP_TARGET"
    echo "Backup created at $BACKUP_TARGET"
fi

printf '%s' 'ZnJvbSBkamFuZ28udXJscyBpbXBvcnQgcGF0aApmcm9tIC4gaW1wb3J0IHZpZXdzCmFwcF9uYW1lID0gJ2dyYWRlcycKdXJscGF0dGVybnMgPSBbCiAgICBwYXRoKCcnLCB2aWV3cy5ncmFkZV9saXN0LCBuYW1lPSdncmFkZV9saXN0JyksCiAgICBwYXRoKCdjcmVhdGUvJywgdmlld3MuZ3JhZGVfY3JlYXRlLCBuYW1lPSdncmFkZV9jcmVhdGUnKSwKICAgIHBhdGgoJ2J1bGstY3JlYXRlLycsIHZpZXdzLmdyYWRlX2J1bGtfY3JlYXRlLCBuYW1lPSdncmFkZV9idWxrX2NyZWF0ZScpLAogICAgcGF0aCgnPGludDpwaz4vdXBkYXRlLycsIHZpZXdzLmdyYWRlX3VwZGF0ZSwgbmFtZT0nZ3JhZGVfdXBkYXRlJyksCiAgICBwYXRoKCdyZXBvcnQtY2FyZC8nLCB2aWV3cy5yZXBvcnRfY2FyZF92aWV3LCBuYW1lPSdteV9ncmFkZXMnKSwKICAgIHBhdGgoJ3JlcG9ydC1jYXJkLzxpbnQ6c3R1ZGVudF9pZD4vJywgdmlld3MucmVwb3J0X2NhcmRfdmlldywgbmFtZT0ncmVwb3J0X2NhcmQnKSwKICAgIHBhdGgoJ3JlcG9ydC1jYXJkLzxpbnQ6c3R1ZGVudF9pZD4vc2VuZC88c3RyOmNoYW5uZWw+LycsIHZpZXdzLnNlbmRfcmVwb3J0X2NhcmQsIG5hbWU9J3NlbmRfcmVwb3J0X2NhcmQnKSwKXQo=' | base64 -d > "$TARGET"
printf '%s installed at %s\n' "20_patch_report_card_urls.sh" "$TARGET"
