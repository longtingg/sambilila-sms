#!/usr/bin/env bash
set -euo pipefail
PROJECT_DIR="/home/encrypted/sambilila-sms"
VENV="/home/encrypted/.virtualenvs/sambilila-sms-venv"
cd "$PROJECT_DIR"
source "$VENV/bin/activate"
python manage.py check
python manage.py test grades --verbosity 1
python manage.py collectstatic --noinput
python manage.py check --deploy
printf '%s\n' 'Report-card feature validation completed. Reload the PythonAnywhere Web app.'
