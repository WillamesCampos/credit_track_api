# IOF calculation rules for loans

IOF (*Imposto sobre Operações Financeiras*) is the Brazilian tax on credit
operations. These are the rules for individuals implemented by
`IOFCalculatorService`.

## Rates (individuals)

### 1. Fixed rate
- **Rate:** 0.38% of the total loan amount
- **Formula:** `loan.amount * 0.0038`
- **When:** calculated once, on the principal

### 2. Daily rate
- **Rate:** 0.0082% per day
- **Base:** the original loan amount (`loan.amount`)
- **Period:** days between `request_date` and `reference_date` (today or a given date)
- **Cap:** at most 3% per year (365 days)
- **Formula:** `loan.amount * 0.000082 * days`
- **Cap applied:** `min(iof_daily, loan.amount * 0.03)`

### 3. Total IOF
- **Formula:** `Fixed IOF + Daily IOF`
- **Full expression:**
  ```
  IOF = (loan.amount * 0.0038) + min(loan.amount * 0.000082 * days, loan.amount * 0.03)
  ```

## Notes

1. **Base:** daily IOF is calculated on the **original loan amount** (`loan.amount`), **not on the current outstanding balance**.
2. **Not charged on interest:** IOF applies to the principal only.
3. **Collection:** IOF is charged when the credit is released, but here it is calculated dynamically.
4. **Annual cap:** the 3% cap applies per loan, not globally.

## Example

**Loan:** R$ 10,000.00
**Request date:** 2024-01-01
**Reference date:** 2024-07-01 (180 days)

- **Fixed IOF:** R$ 10,000.00 × 0.38% = R$ 38.00
- **Daily IOF:** R$ 10,000.00 × 0.0082% × 180 days = R$ 147.60
- **Total IOF:** R$ 38.00 + R$ 147.60 = R$ 185.60

**With the cap** (e.g. 400 days):
- **Fixed IOF:** R$ 10,000.00 × 0.38% = R$ 38.00
- **Daily IOF (uncapped):** R$ 10,000.00 × 0.0082% × 400 = R$ 328.00
- **Daily IOF (capped):** min(R$ 328.00, R$ 10,000.00 × 3%) = R$ 300.00
- **Total IOF:** R$ 38.00 + R$ 300.00 = R$ 338.00

## Effect on the outstanding balance

IOF is part of the outstanding balance:

```
Outstanding balance = (Principal + Compound interest + IOF) - Total paid
```

Where:
- **Principal:** `loan.amount`
- **Compound interest:** calculated monthly on the principal
- **IOF:** fixed + daily IOF (on the original principal)
- **Total paid:** the sum of all payments
