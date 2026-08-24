# Report-card installation sequence

Run scripts 16 through 26 in order from the PythonAnywhere Bash console. Each source-file script creates a unique backup under `.sambilila-backups/report-card-*`, writes only its named file, and is idempotent. Run script 27 last for checks, tests, static collection, and deployment validation. No database migration is required because this feature does not add models.
