#!/usr/bin/env bash
set -Eeuo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
VENV_DIR="/home/encrypted/.virtualenvs/sambilila-sms-venv"
BRANCH="main"

printf '\n=== Sambilila public-home deployment ===\n'
printf 'Project: %s\n' "$PROJECT_DIR"
printf 'Branch:  %s\n\n' "$BRANCH"

if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "ERROR: Project directory does not exist: $PROJECT_DIR" >&2
    exit 1
fi

if [[ ! -d "$PROJECT_DIR/.git" ]]; then
    echo "ERROR: $PROJECT_DIR is not a Git clone." >&2
    echo "Clone https://github.com/longtingg/sambilila-sms into this directory first." >&2
    exit 1
fi

if [[ ! -x "$VENV_DIR/bin/python" ]]; then
    echo "ERROR: Virtual environment Python was not found at $VENV_DIR/bin/python" >&2
    exit 1
fi

cd "$PROJECT_DIR"

REMOTE_URL="$(git remote get-url origin 2>/dev/null || true)"
if [[ -z "$REMOTE_URL" ]]; then
    echo "ERROR: No GitHub origin is configured for this project." >&2
    exit 1
fi

if [[ -n "$(git status --porcelain)" ]]; then
    echo "ERROR: Local changes or untracked files were found." >&2
    echo "Commit, stash, or remove them before running this deployment script:" >&2
    git status --short >&2
    exit 1
fi

printf '%s\n' 'Fetching the latest committed update...'
git fetch origin "$BRANCH"
git pull --ff-only origin "$BRANCH"

# Activate the already-created PythonAnywhere environment.
source "$VENV_DIR/bin/activate"

# These directories are runtime/deployment directories and do not change the database.
mkdir -p media staticfiles

printf '%s\n' 'Running Django deployment checks...'
python manage.py check --deploy

printf '%s\n' 'Collecting CSS and JavaScript assets...'
python manage.py collectstatic --noinput

printf '\n%s\n' 'Deployment preparation completed successfully.'
printf '%s\n' 'No database reset or migration was performed because this update changes only public templates, CSS, JavaScript, and the news endpoint.'
printf '%s\n' 'Now open the PythonAnywhere Web tab and click Reload.'
printf '%s\n' 'Verify: https://encrypted.pythonanywhere.com/'
printf '%s\n\n' 'Verify: https://encrypted.pythonanywhere.com/accounts/login/'
