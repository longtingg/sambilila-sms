# Offline PDF downloads

Sambilila Core generates lightweight PDF documents with ReportLab, so PythonAnywhere does not need a browser renderer or system-level PDF package.

## Staff permissions

Administrators and superusers can download individual published report cards, whole-school report-card bundles, and whole-school class lists. A teacher can download only the individual report cards, report-card bundle, and class list for a class where that teacher is assigned as `class_teacher`.

## Routes

| Document | URL pattern | Scope |
|---|---|---|
| Individual report card | `/downloads/report-card/<student_id>.pdf` | Student; teacher must own the class, admin can access all |
| Whole-school report cards | `/downloads/report-cards.pdf` | Admin/superuser only |
| Class report-card bundle | `/downloads/report-cards/<class_id>.pdf` | Assigned teacher or admin |
| Whole-school class list | `/downloads/class-list.pdf` | Admin/superuser only |
| Class list | `/downloads/class-list/<class_id>.pdf` | Assigned teacher or admin |

Only **published** report cards are included. If no published report cards exist, the generated PDF states that the grade teacher or school office should be contacted.

## PythonAnywhere installation

The one-file installer sequence is in `deployment_steps/28_add_pdf_documents.sh` through `deployment_steps/38_validate_pdf_downloads.sh`. Run them in order from `/home/encrypted/sambilila-sms`. The dependency installer adds `reportlab==4.2.2`; after installing it, run `collectstatic` and the validation script.

No database migration is needed because this feature adds no models. Each file-changing installer keeps a unique backup under `.sambilila-backups/pdf-*` and does not modify `.env`, `db.sqlite3`, or media files.
