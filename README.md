# SkillForge

SkillForge is a Django and SQLite workspace for organizing programming projects,
tracking technical skills, saving learning resources, and recording learning
activities.

## Features

- Secure registration, username/email login, logout, and password changes.
- User-owned project, skill, resource, and learning activity records.
- Project search, filters, sorting, pagination, progress, and deadlines.
- Skill proficiency and progress tracking with related projects.
- Learning resource URL validation, status tracking, and external links.
- Learning activity history with date, skill, project, and duration filters.
- Code practice prompts for Python, JavaScript, and C++ with exact saved-answer
  comparison only; submitted code is never executed.
- Database-backed dashboard statistics and Chart.js visualizations.
- Responsive Bootstrap-based interface with mobile navigation.
- Django Admin integration and custom production error pages.

## Local setup

PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. The default local settings use SQLite,
console email, and `DEBUG=True`.

The authenticated Code Practice page is available at `/practice/`. It compares
the submitted editor text with the stored answer and does not compile or run
user code.

Run validation:

```powershell
python manage.py check
python manage.py test
python manage.py makemigrations --check --dry-run
```

## Configuration

The application reads these environment variables:

- `DJANGO_DEBUG`: `True` locally; set to `False` in production.
- `DJANGO_SECRET_KEY`: long, random, private production secret.
- `DJANGO_ALLOWED_HOSTS`: comma-separated production hostnames.
- `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, and
  `EMAIL_USE_TLS`: SMTP settings if the app sends email.

Never commit `.env`, database files, credentials, or production secrets.

## Render deployment

Create a Render Web Service connected to this repository:

- **Build command**

  ```text
  pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
  ```

- **Start command**

  ```text
  gunicorn skillforge.wsgi:application
  ```

Set these Render environment variables:

```text
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=<generated-random-secret>
DJANGO_ALLOWED_HOSTS=<your-render-host>.onrender.com
```

Add SMTP variables only if email delivery is required. After deployment, run
the production check locally with equivalent values:

```powershell
$env:DJANGO_DEBUG="False"
$env:DJANGO_SECRET_KEY="a-long-random-secret-with-many-unique-characters"
$env:DJANGO_ALLOWED_HOSTS="example.com"
python manage.py check --deploy
```

## SQLite and backups

SQLite is appropriate for local development and a small, low-concurrency
deployment. It stores data in `db.sqlite3` and should be backed up before
deployments or schema changes:

```powershell
Copy-Item db.sqlite3 db.sqlite3.backup
```

SQLite filesystem storage is not a durable shared database on many free
hosting services. For multiple concurrent users, persistent backups, or
horizontal scaling, migrate to PostgreSQL:

1. Provision PostgreSQL and store its URL in an environment variable.
2. Add the PostgreSQL Django database backend and configure `DATABASES`.
3. Run `python manage.py migrate`.
4. Export/import application data with a planned data migration.
5. Keep SQLite for local development only if desired.

Uploaded media is also local filesystem storage. Use persistent storage or an
object-storage service before enabling profile uploads in production.

## Project structure

The project separates responsibilities into `accounts`, `projects`, `skills`,
`resources`, `activities`, `codepractice`, and `dashboard` Django apps.
Templates are rendered by Django; static CSS and JavaScript live under
`static/`.
