# Docker setup

This folder holds the Docker configuration for the Credit Track application.

## Files

- **Dockerfile:** the Django application image
- **docker-compose.yaml:** service orchestration (Django + PostgreSQL)

## Usage

### Requirements

- Docker and Docker Compose
- A `.env` file at the project root (copy it from `.env_example`)

### Commands

**Start the containers:**
```bash
cd infrastructure
docker-compose up -d
```

**Stop the containers:**
```bash
docker-compose down
```

**Follow the logs:**
```bash
docker-compose logs -f
```

**Run migrations:**
```bash
docker-compose exec web python manage.py migrate
```

**Create a superuser:**
```bash
docker-compose exec web python manage.py createsuperuser
```

**Open the Django shell:**
```bash
docker-compose exec web python manage.py shell
```

## Services

- **web:** Django application (port 8000)
- **db:** PostgreSQL (port 5432)

## Environment variables

Set these in the `.env` file at the project root:

```env
POSTGRES_DB=credit_track_db
POSTGRES_USER=credit_track_user
POSTGRES_PASSWORD=credit_track_password
POSTGRES_HOST=db
POSTGRES_PORT=5432
```

> Note: the PostgreSQL switch in `credit_track/settings.py` is currently commented out, so the application uses SQLite even inside Docker until it is re-enabled.
