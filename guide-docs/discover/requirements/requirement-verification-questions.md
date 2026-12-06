# Module 4: Questions for `decide_claim()`

## Question 1: Handling vendor normalization for duplicates

When comparing vendors to find duplicates, should I:

A) Normalize both the new claim's vendor and the earlier claim's vendor to the same form before comparing (lowercase, single spaces)
B) Only normalize the earlier claims' vendors and compare directly against the new vendor as written
C) Not normalize at all; require exact matches including capitals and spacing
D) Other (please describe)

**Recommended: A** — The docstring says "ignoring capitals and extra spaces" and `claims_store.py` has a `normalise_vendor()` function already doing this. This prevents the same vendor being filed twice under different capitalizations or spacing.

[Answer]: A

---

## Question 2: Date comparison for the 30-day deadline

For the FIN-003 deadline check (expenses at most 30 days old), should I:

A) Calculate the age by subtracting the expense date from today as a timedelta, then check if days <= 30
B) Calculate the age in days and check if 0 <= age <= 30 (inclusive on both ends)
C) Check if the expense date is within the range [today - 30 days, today]
D) Other (please describe)

**Recommended: A** — The test `test_thirty_days_old_passes()` shows that exactly 30 days old (from Dec 7 to Nov 9) should pass, and `test_thirty_one_days_old_is_refused_by_fin_003()` shows 31 days old should fail. This maps to: `(today - expense_date).days <= 30`.

[Answer]: A

---

## Question 3: Order of rule checks and what stops checking

Should `decide_claim()` check the rules in order and return immediately on the first failure, or check all three rules every time?

A) Check in order (FIN-001, FIN-003, FIN-008) and return immediately with "refused" or "manager_review" on first failure
B) Check all three rules always, building the checks list, then decide based on which rules failed
C) Check FIN-008 first (duplicates), then FIN-003, then FIN-001, since the order of precedence matters
D) Other (please describe)

**Recommended: B** — The docstring says "Return {...checks: [...]}" meaning all checks are always returned. The test `test_each_check_says_what_was_compared()` expects three checks even when the claim fails. The decision logic is: duplicates always refuse (FIN-008), then deadline (FIN-003), then anything not clearly passing goes to manager_review.

[Answer]: B

---

## Question 4: When to send a claim to manager_review

A claim should go to "manager_review" with decided_by="" in which cases?

A) Only when the amount is over the meal limit for the grade
B) When the amount is over the limit, OR the grade is unknown/not in the rule card, OR the claim doesn't fail any single rule but isn't clearly approved
C) Any time there is uncertainty or the system lacks information (over limit, unknown grade, etc.), never to "approved"
D) Other (please describe)

**Recommended: C** — The docstring says "anything not clearly fine goes to 'manager_review', never to 'approved'" and the test `test_no_known_limit_for_the_grade_goes_to_the_manager()` confirms that an unknown grade sends the claim to manager_review. This is a safety guardrail: code makes decisions only when certain.

[Answer]: C

---

## Question 5: Return structure for each check

Each check in the "checks" list should include:

A) Only rule_id, passed (True/False), and a brief text description
B) rule_id, name, checked (describing what was compared), and passed (True/False)
C) rule_id, name, checked, passed, and the actual limit or rule text as reference
D) Other (please describe)

**Recommended: B** — The docstring specifies `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`. The test `test_each_check_says_what_was_compared()` checks that `check["checked"]` is non-empty and `check["passed"]` is a boolean. The "checked" field should show what was actually compared, e.g., "1200 against limit 2500" or "2026-12-07 is 2 days old (deadline is 30)".

[Answer]: B

---

## Question 6: Duplicate check with invalid date format

The docstring says earlier_claims has fields vendor and expense_date. Should I:

A) Assume expense_date is always a valid YYYY-MM-DD string and convert it to a date object in the check
B) Parse it as text and use string comparison (since dates in ISO format compare correctly as strings)
C) Assume it's already a date object; don't convert
D) Other (please describe)

**Recommended: A** — The test data uses expense_date as a string like "2026-12-07". The docstring says "Compare dates as dates (datetime.date), never as text", so I should parse the string to a date for safe, semantically correct comparison. This also helps with the duplicate check: use the string as-is for the (vendor, date_string) pair lookup (they're already normalized in the store), but for FIN-003 timeline, convert to date objects.

[Answer]: A

---
