# Requirement Verification Questions - Module 3a

## Questions

### Q1: Error handling for missing asker
When `getattr(ctx.request_context.meta, "asker_id", None)` returns `None`, what error should the tool raise?

A. Return an empty list (treating it as if the employee has no claims)  
B. Raise `ValueError("No asker_id in request metadata")`  
C. Raise `RuntimeError("No asker_id in request metadata")`  
D. Other (please describe)

**Recommended:** B - ValueError is semantically correct for missing required input data.

[Answer]: B

---

### Q2: Empty input validation
The tool must accept no inputs. Should we use an empty Pydantic model or no input parameter at all in the function signature?

A. Use an empty Pydantic model: `class GetMyExpenseClaimsInput(BaseModel): pass`  
B. Only have `ctx: Context` as the parameter (no input model)  
C. Use an empty dict as default: `input: dict = {}`  
D. Other (please describe)

**Recommended:** A - Explicit empty Pydantic model makes the "no inputs" constraint clear and testable through the schema.

[Answer]: A

---

### Q3: Date field names in output
The CSV has `expense_date` and `submitted_on`. Should these names be kept as-is in the JSON output, or changed for clarity?

A. Keep CSV names: `expense_date`, `submitted_on`  
B. Rename for clarity: `date`, `submitted_date`  
C. Use more explicit names: `transaction_date`, `submission_date`  
D. Other (please describe)

**Recommended:** A - Keep CSV column names for consistency and simplicity.

[Answer]: A

---

### Q4: Handling unknown employee IDs
When the asker_id exists in the request but the employee has no claims in the CSV, what should the tool return?

A. Empty list `[]`  
B. Error message stating "No claims found for employee"  
C. Return `null` or `None`  
D. Other (please describe)

**Recommended:** A - Empty list is the natural representation of "zero claims" and matches the test expectation.

[Answer]: A

---

### Q5: Amount field formatting
Claim amounts are integers in the CSV (e.g., 650, 900). How should they appear in the JSON?

A. Keep as integers: `"amount": 650`  
B. Format as strings with rupee symbol: `"amount": "₹650"`  
C. Format as floats with decimals: `"amount": 650.00`  
D. Other (please describe)

**Recommended:** A - Keep as integers matching the CSV. The description states "amounts in rupees" so the unit is documented.

[Answer]: A

---

### Q6: Logging detail level
What should be logged when the tool is called?

A. Only log the asker_id: `logger.info("get_my_expense_claims called by %s", asker_id)`  
B. Log asker_id and claim count: `logger.info("get_my_expense_claims returned %d claims for %s", count, asker_id)`  
C. Log nothing (only stderr for errors)  
D. Other (please describe)

**Recommended:** A - Consistent with the `search_handbook` pattern, which logs only the asker.

[Answer]: A

---

## Assumptions

1. **CSV file location**: The expense claims CSV is at `data/expense_claims.csv` relative to the project root.

2. **CSV format is stable**: All rows have exactly the columns shown in the sample: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

3. **Date sorting field**: "Newest first" means sorted by `submitted_on` date descending (the date the claim was filed, not the expense date).

4. **CSV encoding**: The CSV is UTF-8 encoded.

5. **No pagination needed**: All of an employee's claims fit in one response (reasonable for a laptop-based help desk with synthetic data).

6. **Empty `decided_by` field**: Some claims have an empty `decided_by` (like EXP-0033). This is valid and should be preserved as an empty string in the JSON output.

7. **Date format in CSV**: Dates are already in YYYY-MM-DD format in the CSV, so no conversion is needed.

8. **No validation of claim data**: The tool returns claims as-is from the CSV; it doesn't validate that amounts are reasonable or that statuses are valid values.

If any assumption is incorrect, please let me know before I write the requirements document.
