# Offline PDF installer sequence

Run scripts 28 through 36 in order from `/home/encrypted/sambilila-sms`, then run 37. Each file-changing script creates a unique backup under `.sambilila-backups/pdf-*`. The scripts are safe to rerun and do not reset the database or change `.env`. Report-card data is limited by role: assigned teachers receive only their class; administrators receive whole-school files.
