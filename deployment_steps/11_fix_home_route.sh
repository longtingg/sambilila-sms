#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/home/encrypted/sambilila-sms"
TARGET="$PROJECT_DIR/sambilila_core/views.py"
BACKUP_DIR="$PROJECT_DIR/.sambilila-backups/sambilila_core_views.py-$(date +%Y%m%d-%H%M%S)-$$"
BACKUP_TARGET="$BACKUP_DIR/sambilila_core/views.py"

if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "ERROR: Missing project directory: $PROJECT_DIR" >&2
    exit 1
fi
if [[ ! -f "$PROJECT_DIR/templates/core/home.html" ]]; then
    echo "ERROR: templates/core/home.html is missing. Run installer step 02 first." >&2
    exit 1
fi
if [[ ! -f "$TARGET" ]]; then
    echo "ERROR: Missing $TARGET" >&2
    exit 1
fi

mkdir -p "$(dirname "$BACKUP_TARGET")"
cp -a "$TARGET" "$BACKUP_TARGET"

python3 - "$TARGET" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
text = path.read_text()

if "return render(request, 'core/home.html'" in text:
    print("Home route is already configured; no change made.")
    raise SystemExit(0)

replacement = '''def home_redirect(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    quotes = [
        {
            'kind': 'Zambian reflection',
            'quote': 'Today I can stand here as President of this country. How can we thank this country called Zambia! See what education can do! See what anyone of us can become!',
            'attribution': 'President Hakainde Hichilema',
            'source': 'Official State House address, 2025',
            'source_url': 'https://www.sh.gov.zm/president-hichilema-tells-his-story-see-what-education-can-do/',
        },
        {
            'kind': 'Zambian reflection',
            'quote': 'Rain or no rain, we went to school.',
            'attribution': 'President Hakainde Hichilema',
            'source': 'Personal reflection shared at the 2025 Zambian Man of the Year awards',
            'source_url': 'https://www.sh.gov.zm/president-hichilema-tells-his-story-see-what-education-can-do/',
        },
        {
            'kind': 'African proverb',
            'quote': 'If you want to go fast, go alone. If you want to go far, go together.',
            'attribution': 'Widely shared African proverb',
            'source': 'A reminder that learning is a community practice.',
            'source_url': 'https://en.wikipedia.org/wiki/African_proverbs',
        },
        {
            'kind': 'Asian proverb',
            'quote': 'A journey of a thousand miles begins with a single step.',
            'attribution': 'Traditional Chinese proverb, commonly attributed to Laozi',
            'source': 'A small step in learning is still movement.',
            'source_url': 'https://en.wikipedia.org/wiki/A_journey_of_a_thousand_miles_begins_with_a_single_step',
        },
        {
            'kind': 'Sambilila voice',
            'quote': 'A curious mind is a seed. Give it patience, books, and a place to grow.',
            'attribution': 'Sambilila editorial',
            'source': 'For every learner who keeps asking one more question.',
            'source_url': '',
        },
        {
            'kind': 'Sambilila voice',
            'quote': 'Education is not a race to the front; it is a bridge we build so more people can cross.',
            'attribution': 'Sambilila editorial',
            'source': 'Learning becomes powerful when it is shared.',
            'source_url': '',
        },
    ]
    return render(request, 'core/home.html', {'quotes': quotes})'''

pattern = r"def home_redirect\(request\):.*?(?=\n\ndef _related_or_none)"
updated, count = re.subn(pattern, replacement, text, count=1, flags=re.S)
if count != 1:
    raise SystemExit("ERROR: Could not locate home_redirect; no change made.")
path.write_text(updated)
print("Home route repaired: anonymous visitors now render core/home.html.")
PY

printf 'Backup created at: %s\n' "$BACKUP_TARGET"
printf '%s\n' 'Run the final check script after this repair, then reload PythonAnywhere.'
