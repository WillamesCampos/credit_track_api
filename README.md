<div align="center">
  <img width="800" alt="Credit Track — Loans, payments and balances through a REST API." src="./docs/assets/credit-track-banner.png" />

  [![Quality Assurance](https://github.com/WillamesCampos/credit_track_api/actions/workflows/quality-assurance.yml/badge.svg)](https://github.com/WillamesCampos/credit_track_api/actions/workflows/quality-assurance.yml)
</div>

# Credit Track API

A REST API, built with Django and Django REST Framework, for managing loans and
their payments. It calculates each loan's **outstanding balance** on the fly,
with monthly compound interest and IOF (the Brazilian tax on credit operations).

The project started as a technical case ([original challenge](docs/CHALLENGE.md))
and goes beyond the required scope: IOF, protection of critical fields,
filters, OpenAPI docs, Docker and CI.

## Objective

Let each user:

- Manage their loans (create, list, view, update and delete)
- Record the payments made on them
- See the up-to-date outstanding balance of every loan
- Get compound interest and IOF calculated automatically

Data is strictly isolated per user, and the API is authenticated with JWT.

## Highlights

- **Outstanding balance computed at read time:** `(Principal + Compound interest + IOF) - Total paid`, so there is no stored value to drift out of sync.
- **IOF:** a fixed 0.38% plus 0.0082% per day on the original amount, capped at 3% per year ([rules](IOF_CALCULATION_RULES.md)).
- **Business rules:** a payment cannot exceed the outstanding balance, predate the loan or be in the future. Once a loan has payments, its critical fields (`amount`, `interest_rate`, `bank`, `customer`, `owner`) become read-only.
- **Layered architecture:** models, serializers and views on top of reusable **services** (interest, IOF, balance, aggregation, validation), orchestrated by **use cases**.
- **Quality:** pytest with coverage enforced above 75%, ruff for linting and formatting, and a GitHub Actions pipeline running both on every pull request.

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, Django 6, Django REST Framework, Poetry |
| Auth | `djangorestframework-simplejwt` (JWT) |
| API docs | `drf-spectacular` (OpenAPI, Swagger UI, ReDoc) |
| Filtering | `django-filter`, DRF search and ordering |
| Database | PostgreSQL (Docker Compose, or set `POSTGRES_HOST`); SQLite when `POSTGRES_HOST` is unset |
| Quality | pytest, pytest-django, factory-boy, freezegun, ruff |
| Delivery | Docker, Docker Compose, GitHub Actions |

## Getting started

**Requirements:** Python 3.12+ and Poetry (or Docker).

```bash
# 1. Dependencies
poetry install

# 2. Configuration: copy the example and set DJANGO_SECRET_KEY
cp .env_example .env

# 3. Database and server (http://localhost:8000)
make migrate
make run

# Optional: a superuser for the Django admin
python manage.py createsuperuser
```

With Docker (Django + PostgreSQL): `make up`. See [infrastructure/README.md](infrastructure/README.md).

## API

All routes live under `/api/v1/`:

| Area | Endpoints |
|---|---|
| Auth | `POST auth/token/`, `POST auth/token/refresh/` |
| Loans | `GET/POST loans/`, `GET/PATCH/DELETE loans/{uuid}/` (detail includes outstanding balance and IOF) |
| Payments | `GET/POST payments/`, `GET/PATCH/DELETE payments/{uuid}/` |
| Docs | `swagger-ui/`, `redoc/`, `schema/` |

```bash
# Get a token
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "password"}'

# Create a loan
curl -X POST http://localhost:8000/api/v1/loans/ \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{"bank": "Example Bank", "customer": "Jane Doe", "amount": 10000.00, "interest_rate": 2.5}'

# View it, with outstanding balance and IOF
curl http://localhost:8000/api/v1/loans/{uuid}/ -H "Authorization: Bearer {token}"
```

## Common commands

| Command | Description |
|---|---|
| `make migrations` / `make migrate` | Create and apply migrations |
| `make run` / `make shell` | Development server and Django shell |
| `make test` | Test suite with a coverage report |
| `make lint` | Format, check and fix with ruff |
| `make up` / `make docker-down` | Start and stop the Docker stack |

## Project structure

```
apps/
├── core/       # custom User, base model, base service/use case, test factories
├── loans/      # Loan model, serializers, views, filters
│   ├── services/   # interest, IOF, outstanding balance, payment aggregation/validation
│   └── use_cases/  # calculate outstanding balance, validate payment
└── payments/   # Payment model, serializers, views, filters
credit_track/   # Django settings and URLs
infrastructure/ # Dockerfile and docker-compose
```

## Next steps

- Loan status (`ACTIVE`, `PAID_OFF`, `DEFAULTED`, ...) and expiration dates
- Credit analysis through a separate bureau service, fed by events
- E-mail notifications (loan created, payment confirmed, due-date reminders) sent asynchronously
- PDF payment history and loan statements
- Row locking (`select_for_update`) to prevent concurrent overpayment

Design decisions and the full roadmap are in [DEVELOPER_NOTES.md](DEVELOPER_NOTES.md);
the change history is in [CHANGELOG.md](CHANGELOG.md).

## Author

**Willames Campos** · [GitHub](https://github.com/WillamesCampos) · willwjccampos@gmail.com
