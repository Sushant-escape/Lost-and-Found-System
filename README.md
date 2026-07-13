# Lost & Found System (Django)

A working Django implementation of the Lost & Found class diagram:
`User`, `Admin`, `Lost_Items`, `Found_Item`, `MatchEngine`, and the
reporting/analytics side of `Admin` (implemented as `AdminReport`,
since a diagram can't literally reuse the same class name twice).

## Where each diagram class lives

| Diagram class | File |
|---|---|
| User | `core/models/user.py` |
| Admin (manageReport/updateItemStatus/verifyClaim) | `core/models/admin_profile.py` |
| Lost_Items | `core/models/lost_item.py` |
| Found_Item | `core/models/found_item.py` |
| MatchEngine | `core/models/match_engine.py` |
| Admin (statsData/generateCharts) | `core/models/admin_report.py` (renamed `AdminReport`) |

Views are split the same way, one file per responsibility:
`core/views/auth_views.py`, `item_views.py`, `match_views.py`, `admin_views.py`.

## 1. Set up a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

## 3. Create an admin/superuser (to access /django-admin/ and the Admin Panel)

```bash
python manage.py createsuperuser
```

After creating it, you can also flip any normal registered user into an
admin from the Django admin site (`/django-admin/`) by setting their
`role` field to `admin`, or just log in as the superuser — superusers
automatically see the Admin Panel link.

## 4. Run the development server

```bash
python manage.py runserver
```

Visit **http://127.0.0.1:8000/**

## What you can do

- **Register / Login** as a regular user (`User.register()` / `User.login()`).
- **Report a Lost Item** or **Report a Found Item** — this fires
  `MatchEngine.findTextMatch()` + `findImageMatch()` automatically and
  emails (console-logged in dev) both parties if a match scores above
  the threshold (`MatchEngine.sendNotification()`).
- **Browse / search** all lost and found items.
- On an item's detail page, re-run the match engine or confirm "this is
  my item".
- **Admin Panel** (`/admin-dashboard/`, staff/admin users only):
  `Admin.manageReport()` lists open reports, `updateItemStatus()` lets
  you change an item's status, `verifyClaim()` confirms a match and
  marks both items claimed, and `AdminReport.generateCharts()` feeds
  the Chart.js bar charts on the page.

## Notes

- SQLite is used by default (`db.sqlite3`) — swap the `DATABASES` setting
  in `lostfound_site/settings.py` for Postgres/MySQL in production.
- Uploaded images are stored under `media/` and served via Django's
  static file handling in `DEBUG` mode only; configure a real media
  host (S3, etc.) for production.
- Email notifications use Django's console backend in development, so
  "sent" emails print to your terminal instead of actually sending —
  swap `EMAIL_BACKEND` in `settings.py` for a real SMTP backend to go live.
- This sandbox has no internet access, so the code wasn't executed with
  a live Django server here — but it was syntax-checked file by file.
  Please run the steps above locally to boot it.
