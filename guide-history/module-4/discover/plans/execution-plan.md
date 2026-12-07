# Module 4 Execution Plan

## Overview

Fill `decide_claim()` in `claim_rules.py` with three expense-approval rules. The function is pure Python: no AI, files, or database. All dependencies arrive as arguments. This makes it easy to test and impossible to fool.

## Work Units

### Unit 1: Set Up and Normalize Vendors (5 min)
- Import `claims_store` to use its `normalise_vendor()` function (already exists)
- Import `datetime.date` for date parsing and comparison
- Build a set of `(normalised_vendor, expense_date)` tuples from `earlier_claims` for O(1) duplicate lookup
- This set is built once at the start and used for all three checks

### Unit 2: Implement FIN-001 (Meal Limit by Grade)
- Look up the employee's grade in `claim["grade"]`
- If grade is not in `rules["meal_limit"]`, mark as failed (uncertainty → manager_review)
- If grade is known, check if `claim["amount"]` ≤ limit for that grade
- Build check dict: rule_id="FIN-001", name="Meal limit for grade {grade}", checked="{amount} against {limit}", passed=(True/False)

### Unit 3: Implement FIN-003 (30-Day Deadline)
- Parse `claim["expense_date"]` from "YYYY-MM-DD" string to `datetime.date`
- Calculate age as `(today - expense_date).days`
- Check if age ≤ `rules["max_age_days"]` (30)
- Build check dict: rule_id="FIN-003", name="Expense within 30-day deadline", checked="{expense_date} is {age} days old (deadline is {max_age})", passed=(True/False)

### Unit 4: Implement FIN-008 (No Duplicates)
- Use the pre-built set of `(normalised_vendor, expense_date)` pairs
- Normalize the current claim's vendor
- Check if `(normalised_vendor, claim["expense_date"])` is in the set
- Build check dict: rule_id="FIN-008", name="Not a duplicate claim", checked="vendor {normalised} and date {date} not found in earlier claims", passed=(True/False)

### Unit 5: Decision Logic and Return
- Collect all three checks in order: FIN-001, FIN-003, FIN-008
- **Precedence:** Check duplicates first (FIN-008 → "refused"); if not duplicate, check deadline (FIN-003 → "refused"); if deadline OK, check meal limit and uncertainty (anything not clearly passing → "manager_review")
- **Approval condition:** All three rules pass AND grade is known → decision="approved", decided_by="AUTO-001"
- **Refused condition:** FIN-008 duplicate → "refused", decided_by="FIN-008"; else FIN-003 expired → "refused", decided_by="FIN-003"
- **Manager review condition:** FIN-001 fails (over limit or unknown grade), or no prior reason to refuse → "manager_review", decided_by=""
- Return dict: `{"decision": ..., "decided_by": ..., "checks": [...]}`

## Tests to Pass

1. **test_a_claim_that_passes_all_three_rules_is_approved()** — ₹1200, grade 3, 2 days old, no earlier claims → approved, AUTO-001
2. **test_exactly_at_the_meal_limit_passes()** — ₹2500, grade 3 → approved
3. **test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()** — ₹2501, grade 3 → manager_review
4. **test_the_limit_depends_on_the_grade()** — ₹1800 against grades 1 (fails) and 2 (passes)
5. **test_no_known_limit_for_the_grade_goes_to_the_manager()** — grade="" → manager_review
6. **test_thirty_days_old_passes()** — expense 2026-11-09, today 2026-12-09 (30 days) → approved
7. **test_thirty_one_days_old_is_refused_by_fin_003()** — expense 2026-11-08, today 2026-12-09 (31 days) → refused, FIN-003
8. **test_a_duplicate_is_refused_by_fin_008()** — vendor "Cafe  Aroma ", earlier "CAFE AROMA", same date → refused, FIN-008
9. **test_same_vendor_on_another_day_is_not_a_duplicate()** — same vendor, different date → approved
10. **test_a_duplicate_wins_over_the_deadline()** — duplicate on day 31 → refused, FIN-008 (not FIN-003)
11. **test_each_check_says_what_was_compared()** — all checks have non-empty "checked" field and boolean "passed"

## What Will NOT Be Done

- No changes to other files (claim_decision.py, claims_store.py, receipt_flow.py, etc.)
- No new files; only fill `decide_claim()` in `claim_rules.py`
- No extra validation or error handling beyond what's described
- No configurability or flexibility beyond the three rules

## Code Structure

```python
def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    # 1. Import and setup (normalize vendors, build duplicate set)
    # 2. Initialize checks list
    # 3. Check FIN-001 (meal limit)
    # 4. Check FIN-003 (30-day deadline)
    # 5. Check FIN-008 (duplicates)
    # 6. Decision logic (precedence: duplicate → deadline → meal limit/uncertainty)
    # 7. Return {"decision": ..., "decided_by": ..., "checks": [...]}
```

## Verification

After code is written:
- Run `uv run pytest tests/test_module4.py` — all 10 tests must pass
- Run `uv run pytest` — all tests (earlier modules too) must pass
- Run `uv run ask.py --receipt receipts/RC-14.png --as E012` → waits for confirm
- Run `uv run ask.py "Yes, file it" --as E012` → "Approved automatically (AUTO-001)"
- Run `uv run check.py` → passes every check
