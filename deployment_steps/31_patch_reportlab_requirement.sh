#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
TARGET="$PROJECT_DIR/requirements.txt"
BACKUP_DIR="$PROJECT_DIR/.sambilila-backups/pdf-31_patch_reportlab_requirement-$(date +%Y%m%d-%H%M%S)-$$"
BACKUP_TARGET="$BACKUP_DIR/requirements.txt"

if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "ERROR: Missing project directory: $PROJECT_DIR" >&2
    exit 1
fi

if [[ -f "$TARGET" ]] && grep -Fq 'reportlab==4.2.2' "$TARGET"; then
    echo "31_patch_reportlab_requirement.sh: already installed; no change made."
    exit 0
fi


mkdir -p "$(dirname "$TARGET")" "$(dirname "$BACKUP_TARGET")"
if [[ -f "$TARGET" ]]; then
    cp -a "$TARGET" "$BACKUP_TARGET"
    echo "Backup created at $BACKUP_TARGET"
fi
printf '%s' 'RGphbmdvPT01LjAuMQpweWNyeXB0b2RvbWU9PTMuMjAuMAp3aGl0ZW5vaXNlPT02LjYuMApkamFuZ28tY3Jpc3B5LWZvcm1zPT0yLjEKY3Jpc3B5LWJvb3RzdHJhcDU9PTAuNwpweXRob24tZGVjb3VwbGU9PTMuOApyZXBvcnRsYWI9PTQuMi4yCg==' | base64 -d > "$TARGET"
printf '%s installed at %s\n' "31_patch_reportlab_requirement.sh" "$TARGET"
