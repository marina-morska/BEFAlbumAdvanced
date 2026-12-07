# BEF Album — Burgas Eurovision Fan Album

BEF Album is a Django web application for exploring Burgas and Eurovision-themed experiences. Users create an account and album, collect experiences, earn stars and badges, and save memories. Users can also add up to five personal experiences to their album.

## Features

- Account registration, login, and logout using a custom Django user with a display name.
- Public browsing and category filtering for the predefined experiences.
- Private albums with owner-restricted editing and deletion.
- Collection tracking, star totals, progress displays, and automatically awarded badges.
- Personal experience creation, editing, and deletion, limited to five per album.
- A memory for each collected experience, with create, view, edit, and delete pages.
- Image uploads with file type and size validation.
- Public REST API for listing and viewing predefined experiences.
- Responsive custom templates, shared navigation and footer, a reusable form-field partial, a custom template filter, and a custom 404 page.

## Apps

| App | Responsibility |
| --- | --- |
| `accounts` | Custom user, registration and login views, and the `setup_user_groups` management command. |
| `albums` | Albums, collected experiences, memories, owner checks, and the home page. |
| `experiences` | Experience browsing, category filtering, collection, personal experiences, and a custom template filter. |
| `badges` | Badge models, badge-awarding logic, and the Celery task that runs it. |
| `api` | Django REST Framework serializer and public experience list/detail endpoints. |

## Data model

The main models are `User`, `Album`, `Experience`, `CollectedExperience`, `Memory`, `Badge`, and `AlbumBadge`.

`Album` and `Experience` have a many-to-many relationship through `CollectedExperience`. Albums and badges are associated through the `AlbumBadge` join model. Memories belong to an album and an experience. A personal experience optionally records the album that created it. Each user can have one album.

## Requirements

- Python 3.12 or newer
- `pip`
- Redis, for processing badge-awarding tasks asynchronously

The default database is SQLite (`db.sqlite3`), including for a clean local or evaluator setup. PostgreSQL is available as an optional backend: set `DB_ENGINE=postgres` and provide the connection variables described below. PostgreSQL values in `.env` are ignored unless `DB_ENGINE` is set to `postgres`.

## Local setup

From a terminal:

```bash
git clone https://github.com/marina-morska/BEFAlbumAdvanced.git
cd BEFAlbumAdvanced

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env           # Windows: copy .env.example .env

python manage.py migrate
python manage.py loaddata fixtures/initial_data.json
python manage.py setup_user_groups
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. The fixture loads the predefined experiences and badges. The management command creates the `Fan` and `Curator` groups and assigns their configured permissions. Run migrations before loading the fixture or setting up groups. Re-running `migrate` after pulling code applies any new migrations; create migrations for model changes with `python manage.py makemigrations` and apply them with `python manage.py migrate`.

Run the automated tests from the project root with:

```bash
python manage.py test
```

The tests cover accounts, albums, experiences, badges, image validation, and the public API.

To process badge-awarding tasks locally, start Redis and run a Celery worker in a separate terminal with the virtual environment activated:

```bash
celery -A djangoprojectalbum worker --loglevel=info
```

The task broker and result backend are configured as `redis://localhost:6379/0` in the Django settings.

## Environment variables

Copy `.env.example` to `.env` in the project root and set these values:

| Variable | Local example | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | `your-secret-key-here` | Django secret key. Use a private, randomly generated value outside local development. |
| `DEBUG` | `True` | Debug mode is enabled only when the value is exactly `True`. Set it to `False` in production. |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost` | Comma-separated allowed host names. |
| `DB_ENGINE` | `sqlite3` (default) | Set to `postgres` to use PostgreSQL. `sqlite` and `sqlite3` select SQLite; an unsupported value raises a configuration error. |
| `DB_NAME` | — | PostgreSQL database name; required when `DB_ENGINE=postgres`. |
| `DB_USER` | — | PostgreSQL user; required when `DB_ENGINE=postgres`. |
| `DB_PASS` | — | PostgreSQL password; required when `DB_ENGINE=postgres`. |
| `DB_HOST` | — | PostgreSQL host; required when `DB_ENGINE=postgres`. |
| `DB_PORT` | `5432` | PostgreSQL port; defaults to `5432` when omitted. |

To use PostgreSQL locally, add `DB_ENGINE=postgres` to `.env` and set all five PostgreSQL connection variables. The example database values in `.env.example` do not activate PostgreSQL by themselves. Do not commit a real `.env` file or production credentials. Before deploying, configure the database, Redis, allowed hosts, static files, and media storage for the chosen hosting platform.

## Deploying to Railway

Before creating services, check the current Railway plan and usage controls. The Railway trial shown in the dashboard provides $5 of usage credit for up to 30 days; when the credit is exhausted, services stop and Bucket access is suspended. The planned setup uses four services (web, worker, PostgreSQL, Redis) plus a Bucket. Railway’s current Free plan allows three services, so this four-service design will need the Trial or a plan that supports at least four services. Check the plan limits, set a usage alert or hard limit, and decide whether you need the deployment beyond the trial. See [Railway trial details](https://docs.railway.com/pricing/free-trial), [plan limits](https://docs.railway.com/pricing/free-plan), and [cost controls](https://docs.railway.com/pricing/cost-control).

The Railway configuration is kept in environment variables and service settings so local development continues to use SQLite, local Redis, and local media files. The Django production settings read Railway's PostgreSQL and Redis connection variables. Uploaded images can use a private Railway Bucket; Django generates temporary signed image URLs for the site's pages.

### Services

Create these services in one Railway project and environment:

- A web service connected to the `railway-deploy` GitHub branch.
- PostgreSQL.
- Redis.
- A Railway Bucket for uploaded and bundled images.
- A second service from the same repository for the Celery worker. Give it the same database, Redis, secret, and Bucket variables as the web service. The worker does not need a public domain.

Keep PostgreSQL, Redis, and the Bucket private. Add public networking only to the web service.

### Web service commands

Set the web service commands to:

- Build: `python manage.py collectstatic --noinput`
- Pre-deploy: `python manage.py migrate`
- Start: `gunicorn djangoprojectalbum.wsgi:application --bind 0.0.0.0:$PORT`
- Health check path: `/health/`

Generate a Railway domain for the web service. Set `ALLOWED_HOSTS` to that hostname plus `healthcheck.railway.app`. Set `CSRF_TRUSTED_ORIGINS` to the HTTPS origin, including `https://`.

### Web and worker variables

Set these on both the web and worker services. Replace `Postgres`, `Redis`, and `Bucket` in the Railway references with the exact service names shown in your project if they differ.

| Variable | Value |
| --- | --- |
| `SECRET_KEY` | A new, private random Django key; do not reuse the example value. |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `<your-railway-domain>,healthcheck.railway.app` |
| `CSRF_TRUSTED_ORIGINS` | `https://<your-railway-domain>` |
| `DB_ENGINE` | `postgres` |
| `DB_NAME` | `${{Postgres.PGDATABASE}}` |
| `DB_USER` | `${{Postgres.PGUSER}}` |
| `DB_PASS` | `${{Postgres.PGPASSWORD}}` |
| `DB_HOST` | `${{Postgres.PGHOST}}` |
| `DB_PORT` | `${{Postgres.PGPORT}}` |
| `REDIS_URL` | `${{Redis.REDIS_URL}}` |
| `AWS_STORAGE_BUCKET_NAME` | `${{Bucket.BUCKET}}` |
| `AWS_ACCESS_KEY_ID` | `${{Bucket.ACCESS_KEY_ID}}` |
| `AWS_SECRET_ACCESS_KEY` | `${{Bucket.SECRET_ACCESS_KEY}}` |
| `AWS_S3_ENDPOINT_URL` | `${{Bucket.ENDPOINT}}` |
| `AWS_S3_REGION_NAME` | `${{Bucket.REGION}}` |

Do not paste real credentials into GitHub or commit a `.env` file. The Bucket is private; signed URLs let the site display images without making the Bucket public. Railway currently bills Bucket storage by size; check the current Railway pricing before creating services.

### Celery worker

Set the worker service's start command to:

```bash
celery -A djangoprojectalbum worker --loglevel=info
```

The worker uses the same `REDIS_URL` and PostgreSQL variables as the web service.

### One-time first deployment setup

After the web service is running migrations, load the initial experiences and badges, set up the groups, create an admin user, and copy the project's bundled image files to the Bucket. Run these once in the Railway service environment:

```bash
python manage.py loaddata fixtures/initial_data.json
python manage.py setup_user_groups
python manage.py createsuperuser
python scripts/upload_seed_media.py
```

Do not run `loaddata` again on each deployment. The media upload script skips files already in the Bucket, so it can be safely repeated if interrupted.

### First-deployment checks

Open the Railway domain and check the home page, CSS, experience and badge images, registration, login, admin, and API. Create a personal experience with an image and confirm it still displays after a redeploy. Collect an experience and confirm the Celery worker processes the badge task. Check the deployment logs before considering the setup complete.

## Static files and uploads

Stylesheets are stored in `static/css/` and served by Django during local development. Uploaded experience images are stored under `media/experiences/`; the project also includes badge images under `media/badges/`. Django serves media files from `media/` while `DEBUG=True`. For deployment, configure a production static-file collection and a persistent media store; the development URL setup does not serve media when debug mode is off. Experience image uploads must be valid image files no larger than 5 MB.

## API

The API uses Django REST Framework. Both endpoints are public and exclude personal experiences.

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/experiences/` | List predefined experiences. An optional `?category=<category>` query parameter filters the list. |
| `GET` | `/api/experiences/<id>/` | Retrieve one predefined experience. |

The response includes the experience ID, title, description, image, category, star value, and star display.

## Screenshots

- [Album](docs/screenshots/album.png)
- [Experiences](docs/screenshots/experiences.png)
- [Personal experiences](docs/screenshots/personal_experiences.png)

## Project layout

```text
BEFAlbumAdvanced/
├── accounts/                 # Custom user, authentication, group setup
├── albums/                   # Albums, collections, memories
├── api/                      # REST API
├── badges/                   # Badge awarding and Celery task
├── experiences/              # Experiences and template filter
├── djangoprojectalbum/       # Django settings, URLs, and Celery app
├── fixtures/                 # Initial experiences and badges
├── media/                    # Local uploaded and supplied images
├── static/                   # CSS assets
├── templates/                # Django templates
├── .env.example              # Local environment variable example
└── requirements.txt          # Python dependencies
```

## Technologies

Python, Django, Django REST Framework, SQLite, Celery, Redis, Pillow, python-dotenv, HTML, and CSS.
