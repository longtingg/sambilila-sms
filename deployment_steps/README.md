# One-file-at-a-time PythonAnywhere installation

These scripts are for the uploaded, non-Git copy at `/home/encrypted/sambilila-sms`.

Run them in order from the PythonAnywhere Bash console. Each script backs up the file it will change under `/home/encrypted/sambilila-sms/.sambilila-backups/<timestamp>/` before writing or patching it. The scripts never delete or recreate `db.sqlite3`, `.env`, `media/`, or existing application data.

```bash
cd /home/encrypted/sambilila-sms

bash deployment_steps/01_add_public_views.sh
bash deployment_steps/02_add_home_template.sh
bash deployment_steps/03_add_public_home_css.sh
bash deployment_steps/04_add_public_home_js.sh
bash deployment_steps/05_patch_home_redirect.sh
bash deployment_steps/06_patch_public_import.sh
bash deployment_steps/07_patch_public_route.sh
bash deployment_steps/08_patch_public_nav.sh
bash deployment_steps/09_patch_public_footer.sh
bash deployment_steps/10_collectstatic_and_check.sh
```

If you are copying these scripts individually from the repository, download one script at a time with:

```bash
curl -fsSL https://raw.githubusercontent.com/longtingg/sambilila-sms/main/deployment_steps/01_add_public_views.sh -o /tmp/01_add_public_views.sh
bash /tmp/01_add_public_views.sh
```

Change the filename and number for each subsequent step. The final step runs `check --deploy` and `collectstatic`; after it succeeds, reload the PythonAnywhere Web app.

If any script reports `Expected original content was not found`, stop. No change is made by that patch script. The earlier steps remain backed up and can be restored from the timestamped backup directory.
