#!/usr/bin/env bash
set -euo pipefail
PROJECT_DIR="/home/encrypted/sambilila-sms"
TARGET="$PROJECT_DIR/grades/urls.py"
BACKUP_DIR="$PROJECT_DIR/.sambilila-backups/report-card-nav-41_patch_report_card_workspace_url-$(date +%Y%m%d-%H%M%S)-$$"
BACKUP_TARGET="$BACKUP_DIR/grades/urls.py"
if [[ ! -d "$PROJECT_DIR" ]]; then echo "ERROR: Missing project directory: $PROJECT_DIR" >&2; exit 1; fi
if [[ ! -f "$TARGET" ]] && [[ "false" == "false" ]]; then echo "ERROR: Missing $TARGET" >&2; exit 1; fi

if [[ -f "$TARGET" ]] && grep -Fq 'report_card_workspace' "$TARGET"; then
    echo "41_patch_report_card_workspace_url.sh: already installed; no change made."
    exit 0
fi

mkdir -p "$(dirname "$TARGET")" "$(dirname "$BACKUP_TARGET")"
if [[ -f "$TARGET" ]]; then cp -a "$TARGET" "$BACKUP_TARGET"; echo "Backup created at $BACKUP_TARGET"; fi
printf '%s' 'ZnJvbSBkamFuZ28udXJscyBpbXBvcnQgcGF0aApmcm9tIC4gaW1wb3J0IHZpZXdzCmFwcF9uYW1lID0gJ2dyYWRlcycKdXJscGF0dGVybnMgPSBbCiAgICBwYXRoKCcnLCB2aWV3cy5ncmFkZV9saXN0LCBuYW1lPSdncmFkZV9saXN0JyksCiAgICBwYXRoKCdjcmVhdGUvJywgdmlld3MuZ3JhZGVfY3JlYXRlLCBuYW1lPSdncmFkZV9jcmVhdGUnKSwKICAgIHBhdGgoJ2J1bGstY3JlYXRlLycsIHZpZXdzLmdyYWRlX2J1bGtfY3JlYXRlLCBuYW1lPSdncmFkZV9idWxrX2NyZWF0ZScpLAogICAgcGF0aCgnPGludDpwaz4vdXBkYXRlLycsIHZpZXdzLmdyYWRlX3VwZGF0ZSwgbmFtZT0nZ3JhZGVfdXBkYXRlJyksCiAgICBwYXRoKCdyZXBvcnQtY2FyZHMvJywgdmlld3MucmVwb3J0X2NhcmRfd29ya3NwYWNlLCBuYW1lPSdyZXBvcnRfY2FyZF93b3Jrc3BhY2UnKSwKICAgIHBhdGgoJ3JlcG9ydC1jYXJkLycsIHZpZXdzLnJlcG9ydF9jYXJkX3ZpZXcsIG5hbWU9J215X2dyYWRlcycpLAogICAgcGF0aCgncmVwb3J0LWNhcmQvPGludDpzdHVkZW50X2lkPi8nLCB2aWV3cy5yZXBvcnRfY2FyZF92aWV3LCBuYW1lPSdyZXBvcnRfY2FyZCcpLAogICAgcGF0aCgncmVwb3J0LWNhcmQvPGludDpzdHVkZW50X2lkPi9zZW5kLzxzdHI6Y2hhbm5lbD4vJywgdmlld3Muc2VuZF9yZXBvcnRfY2FyZCwgbmFtZT0nc2VuZF9yZXBvcnRfY2FyZCcpLApdCg==' | base64 -d > "$TARGET"
printf '%s installed at %s\n' "41_patch_report_card_workspace_url.sh" "$TARGET"
