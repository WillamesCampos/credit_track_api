# Developer Notes

Points raised while designing the architecture and building the API, and the
trade-offs considered, to give context on how the project was put together.

## Why not use `django.contrib.auth.User` directly?

I chose `get_user_model()` because it resolves the user model configured in
Django's settings. If a custom user model is adopted later, the application
picks it up automatically, since it has to be declared in the settings.

## Why annotations instead of storing the remaining loan balance?

For this case, annotations produce a query that already returns the result,
with no risk of inconsistency (the calculation happens at read time). Storing
the value brings the risk of it drifting out of sync; it only pays off with a
much larger volume of payments, where the query would lose performance.

## PaymentAggregatorService: `aggregate()` vs. the prefetch cache

`PaymentAggregatorService` uses `aggregate()` to compute the total paid, even
when the ViewSet has `prefetch_related("payments")`.

**Design decision:**
- `LoanSerializer` (which uses this service) only runs on `retrieve`, `create` and `update`, never on `list`
- Since there is always one object at a time, there is no N+1 problem
- An `aggregate()` query is simple and efficient here
- The code stays simpler, without conditional cache logic

**Future optimization (if needed):**
Check whether the payments are already cached (`loan._prefetched_objects_cache`)
and sum them in Python, skipping the `aggregate()` query. Not needed at the
current scope.

## Race condition in payment validation

`PaymentValidatorService` checks that a payment does not exceed the outstanding
balance by computing the balance at validation time. Under high concurrency,
this can race.

**The problem:**
When two simultaneous requests create payments for the same loan:
1. Both read the same outstanding balance (e.g. R$ 10,250)
2. Both pass validation (e.g. R$ 6,000 <= R$ 10,250)
3. Both are saved
4. Result: an overpayment (total paid = R$ 12,000, above the balance)

**Design decision:**
For this project's scope (a technical case), no locks or extra database checks
were added, to keep the solution simple. A high-concurrency production setup
would need one of:

1. **Pessimistic locking:** `select_for_update()` to lock the loan row while validating and creating the payment
2. **Database validation:** constraints or triggers
3. **Optimistic validation:** retry logic that handles constraint errors

**Impact:**
- Rare under normal (low) concurrency
- Can allow overpayment under high concurrency
- For production, pessimistic locking is recommended

## Locking critical loan fields once payments exist

`LoanSerializer` dynamically makes critical fields `read_only` when the loan
already has payments.

**The problem:**
Changing critical fields after payments exist makes the financial calculations
inconsistent:

1. **`amount`:** breaks the outstanding balance, since payments were made against the original amount
2. **`interest_rate`:** breaks the compound interest, since payments were validated against the original rate
3. **`owner`:** breaks data isolation and could allow unauthorized access
4. **`bank` and `customer`:** informational, but consistency matters for auditing

**Implementation:**
The serializer's `__init__` checks:
- Whether this is an UPDATE (`self.instance` exists)
- Whether the loan has payments (`self.instance.payments.exists()`)
- If both are true, the critical fields become `read_only = True`

**Behavior:**
- **CREATE:** every field can be set
- **UPDATE without payments:** fields can change
- **UPDATE with payments:** critical fields are `read_only`

**Benefits:**
- Keeps the financial calculations sound
- Avoids inconsistencies between payments and loan data
- Preserves historical data for auditing
- Uses DRF's native `read_only`, with no custom validation

## IOFCalculatorService: IOF on loans

`IOFCalculatorService` calculates IOF (the Brazilian tax on credit operations)
following the rules for individuals.

**IOF components:**
1. **Fixed rate:** 0.38% of the original loan amount (charged once)
2. **Daily rate:** 0.0082% per day on the original amount, capped at 3% per year

**Design decisions:**
- Daily IOF is calculated on the original amount (`loan.amount`), not on the current outstanding balance
- The 3% annual cap applies per loan, not globally
- IOF is part of the outstanding balance: `(Principal + Interest + IOF) - Payments`
- Calculated dynamically for a reference date (today or a given date)

**Integration:**
- `OutstandingBalanceCalculatorService` injects `IOFCalculatorService` to include IOF in the balance
- `LoanSerializer` exposes an `iof` field on retrieve, for transparency

See [IOF_CALCULATION_RULES.md](IOF_CALCULATION_RULES.md) for worked examples.

## python-dotenv

The project uses `python-dotenv` to load environment variables from `.env`.

**Design decision:**
- Keeps sensitive configuration (SECRET_KEY, etc.) out of the code
- Supports different environments (dev, staging, production) without code changes
- Loaded in `settings.py` with `dotenv.load_dotenv()`

## Services and use cases

The project separates responsibilities in layers:

**Services (`services/`):**
- Reusable, testable business logic
- Examples: `InterestCalculatorService`, `PaymentAggregatorService`, `IOFCalculatorService`
- Inherit from `BaseService` for consistent logging
- Can be injected as dependencies to ease testing

**Use cases (`use_cases/`):**
- Orchestrate services for a specific use case
- Examples: `CalculateLoanOutstandingBalanceUseCase`, `ValidatePaymentUseCase`
- Inherit from `BaseUseCase`, with an abstract `execute()` method
- Separate application logic from domain logic

**Benefits:**
- Clear separation of responsibilities
- Isolated tests (mocked dependencies)
- More maintainable, extensible code
- Services reused in different contexts

## Logging in services and use cases

Every service and use case inherits from a base class (`BaseService`,
`BaseUseCase`) that provides a configured logger.

**Design decision:**
- Central logger in `credit_track.settings` with console and file handlers
- DEBUG level in development, INFO in production
- Structured messages with the relevant data (UUIDs, amounts, dates)
- Easier debugging and auditing without `print` calls

**Usage:**
- Services log the key calculations (interest, IOF, outstanding balance)
- Use cases log the start and end of each execution
- Messages carry enough context for tracing

## Roadmap and future features

Planned features, grouped by area.

### Loan management

**Loan status:**
- Add a `status` field to `Loan` with choices (e.g. `PENDING`, `ACTIVE`, `PAID_OFF`, `EXPIRED`, `DEFAULTED`)
- Status transitions driven by business rules (full payment, expiration, etc.)
- Expose the current status in serializers and views

**Integration with a credit bureau:**
- Run a credit analysis before a loan is released
- The bureau could be a separate FastAPI application receiving events from this Django app through Kafka, RabbitMQ or Celery

**Loan expiration:**
- Add an `expiration_date` field to `Loan` (default: 12 months after `request_date`)
- Block payments after expiration
- Consider the effect on interest and IOF after expiration

### Insurance

**Insurance app:**
- A new `apps/insurance` app to manage loan insurance
- An `Insurance` model linked to `Loan` (ForeignKey)
- Fields: insurance type, insured amount, premium, contract date, coverage period

**Eligibility:**
- Business rules for eligibility (e.g. minimum loan amount, customer profile)
- Serializer validation to enforce them
- Include the premium in the outstanding balance

### E-mail notifications

**Setup:**
- Configure `django.core.mail` with SMTP (Gmail, SendGrid, AWS SES, etc.)
- E-mail credentials in environment variables
- HTML/text templates per notification type

**Events:**
- **Loan created:** confirmation with the loan details
- **Payment made:** confirmation with the updated balance
- **Payment reminder:** 10 days and 1 day before the due date
- **Upcoming expiration:** an alert shortly before a loan expires (e.g. 7 days)

**Implementation:**
- Django signals (`post_save`, `pre_save`) or async tasks (Celery)
- Never send synchronously inside a view, so the HTTP response is not blocked
- Log sent e-mails for auditing

### PDF documents

**Payment history:**
- `GET /api/v1/loans/{uuid}/payment-history-pdf/`, generating a PDF with:
  - All payments in chronological order
  - Totals paid per period
  - The current outstanding balance
  - Charts (optional)

**Loan statement:**
- `GET /api/v1/loans/{uuid}/invoice-pdf/`, an invoice-style PDF with:
  - Loan summary (amount, rate, period)
  - Interest and IOF breakdown
  - Payments in the period
  - Outstanding balance and next due date

**Suggested tools:**
- `reportlab` or `weasyprint`
- Reusable templates for consistent formatting

### Technical considerations

**Architecture:**
- Keep the separation of responsibilities (services, use cases)
- New services for new business logic (e.g. `InsuranceEligibilityService`, `EmailNotificationService`)
- Async tasks (Celery) for heavy work (PDF generation, e-mail)

**Tests:**
- Unit tests for new services and use cases
- Integration tests for complete flows (e.g. loan created → e-mail sent)
- Mocks for external services (SMTP, PDF generation)

**Performance:**
- Proper database indexes for status and expiration queries
- Pagination on history listings
- Rate limiting to protect the API

**Django settings:**
- As the project grows, split `settings.py` into a `settings` package, one file per concern, for better organization.
