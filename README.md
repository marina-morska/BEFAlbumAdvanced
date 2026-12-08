# BEF Album — Burgas Eurovision Fan Album

BEF Album is a web application built with Django for discovering and collecting experiences inspired by Burgas and Eurovision. Create an account and your own album, explore places and activities, collect experiences, earn stars and badges, and keep personal memories along the way. You can also add up to five personal experiences to your album.

## Explore the application

- Live website: https://befalbumadvanced-production.up.railway.app/
- Administration: https://befalbumadvanced-production.up.railway.app/admin/
- Source code: https://github.com/marina-morska/BEFAlbumAdvanced

The administration area is restricted to authorised users. For administrative access, contact the project owner.

## Features

- Account registration, login, and logout using a custom Django user with a display name.
- Public browsing and category filtering for predefined experiences.
- Private albums with owner-restricted editing and deletion.
- Collection tracking, star totals, progress displays, and automatically awarded badges.
- Personal experience creation, editing, and deletion, limited to five per album.
- Memories for collected experiences, with create, view, edit, and delete functionality.
- Image uploads with file type and size validation.
- Public REST API for listing and viewing predefined experiences.
- Responsive custom templates, shared navigation and footer, reusable form-field partial, custom template filter, and custom 404 and 500 error pages.

## Apps

| App | Responsibility |
|---|---|
| `accounts` | Custom user, registration and login views, and the `setup_user_groups` management command. |
| `albums` | Albums, collected experiences, memories, owner checks, and the home page. |
| `experiences` | Experience browsing, category filtering, collection, personal experiences, and a custom template filter. |
| `badges` | Badge models, badge-awarding logic, and the Celery task that runs it. |
| `api` | Django REST Framework serializer and public experience list/detail endpoints. |

## Data model

The main models are `User`, `Album`, `Experience`, `CollectedExperience`, `Memory`, `Badge`, and `AlbumBadge`.

`Album` and `Experience` have a many-to-many relationship through `CollectedExperience`. Albums and badges are associated through the `AlbumBadge` join model. Memories belong to an album and an experience. A personal experience can optionally record the album that created it. Each user can have one album.

## Technologies

| Area | Technologies |
|---|---|
| Backend | Python, Django |
| API | Django REST Framework |
| Databases | SQLite, PostgreSQL |
| Background tasks | Celery, Redis |
| Image processing | Pillow |
| Configuration | python-dotenv |
| Frontend | Django templates, HTML, CSS |
| Hosting | Railway |

## Deployment

The live application is hosted on Railway.

The repository uses two branches for development and deployment:

- `main` contains the main project source code.
- `railway-deploy` contains the deployment-specific configuration and is used for the Railway deployment.

The production configuration uses environment variables for the Django secret key, database connection, allowed hosts, and production security settings.

Production secrets and credentials are configured in the Railway environment rather than stored in the repository.

## Local setup

### Requirements

- Python 3.12 or newer
- `pip`
- Redis, for processing badge-awarding tasks asynchronously

The default database is SQLite (`db.sqlite3`), including for a clean local setup. PostgreSQL is also available as an optional backend. To use it, set `DB_ENGINE=postgres` and provide the connection variables described below. PostgreSQL values in `.env` are ignored unless `DB_ENGINE` is set to `postgres`.

### Installation

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/marina-morska/BEFAlbumAdvanced.git
cd BEFAlbumAdvanced
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows, activate it with:

```bash
.venv\Scripts\activate
```

Install dependencies and configure the environment:

```bash
pip install -r requirements.txt
cp .env.example .env
```

On Windows, use `copy .env.example .env` instead.

Apply migrations, load the initial data, configure user groups, and start the development server:

```bash
python manage.py migrate
python manage.py loaddata fixtures/initial_data.json
python manage.py setup_user_groups
python manage.py runserver
```

Open http://127.0.0.1:8000/.

The fixture loads the predefined experiences and badges. The management command creates the `Fan` and `Curator` groups and assigns their configured permissions. Run migrations before loading the fixture or setting up groups.

After pulling new code, run `python manage.py migrate` to apply any new migrations. Create migrations for model changes with `python manage.py makemigrations` and apply them with `python manage.py migrate`.

### Tests

Run the automated tests from the project root:

```bash
python manage.py test
```

The tests cover accounts, albums, experiences, badges, image validation, and the public API.

### Background tasks

To process badge-awarding tasks locally, start Redis and run a Celery worker in a separate terminal with the virtual environment activated:

```bash
celery -A djangoprojectalbum worker --loglevel=info
```

The task broker and result backend are configured as `redis://localhost:6379/0` in the Django settings.

## Environment variables

Copy `.env.example` to `.env` in the project root and configure the values you need:

| Variable | Local example | Purpose |
|---|---|---|
| `SECRET_KEY` | `your-secret-key-here` | Django secret key. Use a private, randomly generated value outside local development. |
| `DEBUG` | `True` | Debug mode is enabled only when the value is exactly `True`. Set it to `False` in production. |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost` | Comma-separated allowed host names. |
| `DB_ENGINE` | `sqlite3` (default) | Set to `postgres` to use PostgreSQL. `sqlite` and `sqlite3` select SQLite; unsupported values raise a configuration error. |
| `DB_NAME` | — | PostgreSQL database name; required when `DB_ENGINE=postgres`. |
| `DB_USER` | — | PostgreSQL user; required when `DB_ENGINE=postgres`. |
| `DB_PASS` | — | PostgreSQL password; required when `DB_ENGINE=postgres`. |
| `DB_HOST` | — | PostgreSQL host; required when `DB_ENGINE=postgres`. |
| `DB_PORT` | `5432` | PostgreSQL port; defaults to `5432` when omitted. |

To use PostgreSQL locally, add `DB_ENGINE=postgres` to `.env` and set all five PostgreSQL connection variables. The example database values in `.env.example` do not activate PostgreSQL by themselves.

Do not commit a real `.env` file or production credentials.

## Static files and uploads

Stylesheets are stored in `static/css/`. Uploaded experience images are stored under `media/experiences/`, while badge images are stored under `media/badges/`.

Django serves media files from `media/` when `DEBUG=True`. In production, static-file collection and media storage are configured for the hosting environment. The development URL configuration does not serve media when debug mode is disabled.

Experience image uploads must be valid image files no larger than 5 MB.

## REST API

The API uses Django REST Framework. Both endpoints are public and exclude personal experiences.

| Method | Endpoint | Description |
|---|---|---|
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
