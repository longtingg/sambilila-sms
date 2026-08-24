#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
VENV_DIR="/home/encrypted/.virtualenvs/sambilila-sms-venv"

cd "$PROJECT_DIR"
source "$VENV_DIR/bin/activate"
mkdir -p media staticfiles
python manage.py check --deploy
python manage.py collectstatic --noinput
printf '\nAll public-home files are installed and static assets are collected.\n'
printf 'Reload the PythonAnywhere Web app, then visit https://encrypted.pythonanywhere.com/\n'
