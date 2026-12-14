# The original challenge

This project started as a technical case. The brief, translated from Portuguese:

> Using Django and Django REST Framework, build a REST API that lets users manage loans.

## Acceptance criteria

- Users can create loans and their payments.
- Users can view their loans and payments.
- Users can view the **outstanding balance** of each of their loans.
  - Where and how to show it is up to you.
  - The outstanding balance is how much the customer still owes the bank.
  - It must take the loan's interest rate into account and subtract what has already been paid.
- Users cannot view or edit other users' loans or payments.
- API authentication must be token-based (no user-management endpoints needed).
- A loan holds at least: a random auto-generated identifier, the nominal amount, the monthly interest rate, the IP address that created it, the request date, the bank and the customer.
- A payment holds at least: the loan identifier, the payment date and the payment amount.
- The main features must be covered by tests; which tests add the most value is up to you.

## Extras (optional)

- Outstanding balance using compound interest, pro rata per day.
- A richer financial model: IOF, insurance, etc.

## Evaluation

1. The mandatory requirements
2. Code organization
3. Command of Django and DRF
4. Test approach and coverage
5. Simplicity of the solution
6. PEP 8 compliance
7. Optional requirements
8. Extra features
