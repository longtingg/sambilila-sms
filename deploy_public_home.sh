#!/usr/bin/env bash
set -Eeuo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
VENV_DIR="/home/encrypted/.virtualenvs/sambilila-sms-venv"
BRANCH="main"
REPOSITORY="https://github.com/longtingg/sambilila-sms"
ARCHIVE_URL="${REPOSITORY}/archive/refs/heads/${BRANCH}.tar.gz"
BACKUP_ROOT="/home/encrypted/sambilila-sms-backups"
TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_DIR="${BACKUP_ROOT}/${TIMESTAMP}"
TMP_DIR="$(mktemp -d -t sambilila-deploy-XXXXXX)"

cleanup() {
    rm -rf "$TMP_DIR"
}
trap cleanup EXIT

printf '\n=== Sambilila deployment ===\n'
printf 'Project: %s\n' "$PROJECT_DIR"
printf 'Branch:  %s\n\n' "$BRANCH"

if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "ERROR: Project directory does not exist: $PROJECT_DIR" >&2
    exit 1
fi

if [[ ! -x "$VENV_DIR/bin/python" ]]; then
    echo "ERROR: Virtual environment Python was not found at $VENV_DIR/bin/python" >&2
    exit 1
fi

cd "$PROJECT_DIR"

if [[ -d "$PROJECT_DIR/.git" ]]; then
    printf '%s\n' 'Git clone detected; updating with a fast-forward-only pull.'
    if [[ -n "$(git status --porcelain)" ]]; then
        echo "ERROR: Local Git changes or untracked files were found." >&2
        git status --short >&2
        exit 1
    fi
    git fetch origin "$BRANCH"
    git pull --ff-only origin "$BRANCH"
else
    printf '%s\n' 'Uploaded folder detected; installing the GitHub archive safely.'
    mkdir -p "$BACKUP_DIR"

    # Preserve production-only files before copying the new source tree.
    for item in .env db.sqlite3 media staticfiles audit.log; do
        if [[ -e "$PROJECT_DIR/$item" ]]; then
            cp -a "$PROJECT_DIR/$item" "$BACKUP_DIR/"
        fi
    done

    printf '%s\n' 'Downloading the latest source archive...'
    curl --fail --location --silent --show-error "$ARCHIVE_URL" -o "$TMP_DIR/source.tar.gz"
    tar -xzf "$TMP_DIR/source.tar.gz" -C "$TMP_DIR"
    SOURCE_DIR="$(find "$TMP_DIR" -mindepth 1 -maxdepth 1 -type d -name 'sambilila-sms-*' -print -quit)"

    if [[ -z "$SOURCE_DIR" || ! -f "$SOURCE_DIR/manage.py" ]]; then
        echo "ERROR: The downloaded archive does not contain a valid Django project." >&2
        exit 1
    fi

    # Merge tracked source files. The archive does not contain .env, db.sqlite3,
    # media, or staticfiles because those are intentionally ignored by Git.
    # Do not overwrite this running helper while Bash is executing it.
    tar -C "$SOURCE_DIR" --exclude='deploy_public_home.sh' -cf - . | tar -C "$PROJECT_DIR" -xf -

    # Restore production-only files explicitly as a second safety measure.
    for item in .env db.sqlite3 media staticfiles audit.log; do
        if [[ -e "$BACKUP_DIR/$item" ]]; then
            rm -rf "$PROJECT_DIR/$item"
            cp -a "$BACKUP_DIR/$item" "$PROJECT_DIR/"
        fi
    done

    printf 'Source archive installed. Backup: %s\n' "$BACKUP_DIR"
fi

source "$VENV_DIR/bin/activate"
mkdir -p media staticfiles

printf '%s\n' 'Running Django deployment checks...'
python manage.py check --deploy

printf '%s\n' 'Collecting CSS and JavaScript assets...'
python manage.py collectstatic --noinput

printf '\n%s\n' 'Deployment preparation completed successfully.'
printf '%s\n' 'The database and .env file were preserved; no database reset or migration was performed.'
printf '%s\n' 'Now open the PythonAnywhere Web tab and click Reload.'
printf '%s\n' 'Verify: https://encrypted.pythonanywhere.com/'
printf '%s\n\n' 'Verify: https://encrypted.pythonanywhere.com/accounts/login/'
