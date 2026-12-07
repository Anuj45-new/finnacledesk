# Module 4 Requirements: `decide_claim()`

## Goal

Fill in the `decide_claim()` function in `claim_rules.py` with three expense-approval rules that make decisions entirely in code (no AI, no files, no database). The rules are pure Python: they take arguments, return a decision and audit trail, and can be tested without any external state.

## Functional Requirements

### 1. FIN-001: Meal Limit by Grade
Check if the claim amount is within the meal limit for the employee's grade.
- **Input:** claim.amount, claim.grade, rules["meal_limit"] (a dict mapping grade strings to rupee amounts)
- **Pass condition:** amount ≤ limit for the grade
- **Fail condition:** amount > limit, OR the grade is not in the rule card (unknown grade)
- **Result on fail:** "manager_review" with decided_by="" (uncertainty goes to a manager)
- **Test:** `test_exactly_at_the_meal_limit_passes()` checks ₹2500 ≤ limit for grade 3; `test_one_rupee_over_the_meal_limit_goes_to_the_manager()` checks ₹2501 fails; `test_the_limit_depends_on_the_grade()` checks ₹1800 against grades 1, 2, 3; `test_no_known_limit_for_the_grade_goes_to_the_manager()` checks empty grade fails.

### 2. FIN-003: 30-Day Deadline
Check if the expense date is at most 30 days old (from today).
- **Input:** claim.expense_date (YYYY-MM-DD string), today (a datetime.date), rules["max_age_days"] (30)
- **Pass condition:** `(today - date.fromisoformat(expense_date)).days ≤ 30`
- **Fail condition:** age > 30 days
- **Result on fail:** "refused" with decided_by="FIN-003"
- **Test:** `test_thirty_days_old_passes()` checks 2026-11-09 (30 days before 2026-12-09); `test_thirty_one_days_old_is_refused_by_fin_003()` checks 2026-11-08 (31 days old) is refused.

### 3. FIN-008: No Duplicates
Check if an earlier claim has the same vendor (normalized) and date.
- **Input:** claim.vendor, claim.expense_date, earlier_claims (list of dicts with vendor and expense_date)
- **Vendor normalization:** lowercase, strip leading/trailing spaces, reduce runs of internal spaces to one (use `claims_store.normalise_vendor()` for consistency)
- **Pass condition:** No earlier claim matches (vendor normalized + expense_date)
- **Fail condition:** An earlier claim has the same normalised vendor and date
- **Result on fail:** "refused" with decided_by="FIN-008"
- **Efficiency:** Build a set of `(normalised_vendor, expense_date)` pairs once from earlier_claims; each check is then O(1)
- **Test:** `test_a_duplicate_is_refused_by_fin_008()` checks "Cafe  Aroma " against earlier "CAFE AROMA" on same date; `test_same_vendor_on_another_day_is_not_a_duplicate()` checks same vendor, different date, passes; `test_a_duplicate_wins_over_the_deadline()` confirms FIN-008 takes precedence.

## Guardrails: What Must Never Happen

1. **No approval without certainty:** Anything not clearly passing all three rules goes to "manager_review" (never to "approved"). A claim that fails any rule or lacks information is a person's decision.
2. **Never trust unknown data:** Unknown grades, missing rule entries, or unparseable dates trigger "manager_review", not an error or fallback approval.
3. **Rules run in precedence order:** Duplicates always refuse (FIN-008), then deadline (FIN-003), then meal limit (FIN-001). But all three are checked every time (for the audit trail).
4. **Date semantics:** Dates are compared as date objects (datetime.date), not text, so comparison is unambiguous.
5. **Code only:** No AI, no files, no database—everything the function needs is in the arguments (claim, rules, earlier_claims, today).

## How Each Requirement Will Be Tested

1. **FIN-001 tests:** `test_a_claim_that_passes_all_three_rules_is_approved()` (included in group), `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`, `test_no_known_limit_for_the_grade_goes_to_the_manager()`.
2. **FIN-003 tests:** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`.
3. **FIN-008 tests:** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`, `test_a_duplicate_wins_over_the_deadline()`.
4. **Return structure test:** `test_each_check_says_what_was_compared()` confirms each check has a non-empty "checked" field and a boolean "passed" field.
5. **Integration tests:** All tests in `tests/test_module4.py` must pass. Full test suite (including earlier modules) must pass. Manual test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)".

## Success Criteria

- `uv run pytest tests/test_module4.py` passes all 10 tests.
- `uv run pytest` passes all tests (including earlier modules).
- Manual chat test with RC-14 approves automatically.
- `uv run check.py` passes every check.
