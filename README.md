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

The default local database is SQLite. The repository also contains commented PostgreSQL settings in `djangoprojectalbum/settings.py`; PostgreSQL is not enabled by default.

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

Open <http://127.0.0.1:8000/>. The fixture loads the predefined experiences and badges. The management command creates the `Fan` and `Curator` groups and assigns their configured permissions.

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

Do not commit a real `.env` file or production credentials. The settings currently use SQLite and local Redis; configure the database, Redis, hosts, static files, and media storage for the chosen hosting platform before deploying.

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
