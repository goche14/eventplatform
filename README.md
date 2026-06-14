# Event Management Platform API

A production-ready REST API built with Django 4.2, Django REST Framework, PostgreSQL, Redis, and Celery.

## Features

- JWT Authentication (register, login, logout, refresh, profile)
- Role-based access: Organizer / Attendee
- Full Event CRUD with filtering, search, ordering, pagination
- Nested resources: registrations, reviews, media under each event
- Registration capacity enforcement and status management
- Review system (confirmed attendees only, rating 1–5)
- Redis caching with automatic cache invalidation via signals
- Celery background tasks: confirmation email + daily reminder (Beat)
- File uploads: avatars and event media
- Swagger / ReDoc API documentation
- Docker Compose for full local stack

---

## Project Structure

```
event_platform/
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   └── production.py
│   ├── celery.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── accounts/
│   ├── events/
│   └── notifications/
├── templates/
│   └── emails/
├── tests/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pytest.ini
├── .env.example
└── manage.py
```

---

## Quick Start (Docker)

```bash
cp .env.example .env
docker compose up --build
docker compose exec django python manage.py migrate
docker compose exec django python manage.py createsuperuser
```

API available at: http://localhost:8000

---

## Quick Start (Local)

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # set DB_HOST=localhost, REDIS_URL=redis://localhost:6379/0
python manage.py migrate
python manage.py runserver
# separate terminals:
celery -A config.celery worker --loglevel=info
celery -A config.celery beat --loglevel=info
```

---

## API Endpoints

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register |
| POST | `/api/auth/login/` | Login (returns JWT) |
| POST | `/api/auth/token/refresh/` | Refresh token |
| POST | `/api/auth/logout/` | Logout (blacklist token) |
| GET/PATCH | `/api/auth/me/` | Profile |

### Events
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/events/` | List (filter/search/order) |
| POST | `/api/events/` | Create (organizers only) |
| GET | `/api/events/{id}/` | Retrieve |
| PATCH | `/api/events/{id}/` | Update (owner only) |
| DELETE | `/api/events/{id}/` | Delete (owner only) |
| GET | `/api/events/stats/` | Global statistics |

### Nested
| Method | Endpoint |
|--------|----------|
| GET/POST | `/api/events/{id}/registrations/` |
| PATCH/DELETE | `/api/events/{id}/registrations/{id}/` |
| GET/POST | `/api/events/{id}/reviews/` |
| PATCH/DELETE | `/api/events/{id}/reviews/{id}/` |
| POST | `/api/events/{id}/media/` |

### Docs
| URL | Description |
|-----|-------------|
| `/api/schema/swagger-ui/` | Swagger UI |
| `/api/schema/redoc/` | ReDoc |

---

## Filtering & Search

```
?status=published
?event_type=online
?category=1
?start_date__gte=2024-06-01T00:00:00Z
?start_date__lte=2024-12-31T00:00:00Z
?search=tbilisi
?ordering=start_date
?ordering=-created_at
?page=2
```

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | True / False |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | PostgreSQL |
| `REDIS_URL` | Redis connection |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | SMTP |

---

## Running Tests

```bash
pytest
```
