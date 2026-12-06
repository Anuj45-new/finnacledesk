"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date

import claims_store


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Build a set of (normalised_vendor, expense_date) pairs for O(1) duplicate lookup
    duplicate_set = {
        (claims_store.normalise_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }

    # Step 2: Check FIN-001 (meal limit by grade)
    grade = (claim.get("grade") or "").strip()
    meal_limits = rules.get("meal_limit", {})
    limit_for_grade = meal_limits.get(grade)
    amount = float(claim["amount"])

    fin001_passed = limit_for_grade is not None and amount <= limit_for_grade
    fin001_check = {
        "rule_id": "FIN-001",
        "name": f"Meal limit for grade {grade or 'unknown'}",
        "checked": (f"₹{amount:,.0f}" if amount == int(amount) else f"₹{amount:,.2f}") +
                   (f" against ₹{limit_for_grade:,.0f}" if limit_for_grade is not None else " (no limit for grade)"),
        "passed": fin001_passed,
    }

    # Step 3: Check FIN-003 (30-day deadline)
    expense_date_str = claim["expense_date"]
    expense_date = date.fromisoformat(expense_date_str)
    age_days = (today - expense_date).days
    max_age = rules.get("max_age_days", 30)
    fin003_passed = age_days <= max_age
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Expense within 30-day deadline",
        "checked": f"{expense_date_str} is {age_days} days old (deadline is {max_age})",
        "passed": fin003_passed,
    }

    # Step 4: Check FIN-008 (no duplicates)
    normalised_vendor = claims_store.normalise_vendor(claim["vendor"])
    fin008_passed = (normalised_vendor, expense_date_str) not in duplicate_set
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": f"vendor '{normalised_vendor}' and date {expense_date_str} not found in earlier claims",
        "passed": fin008_passed,
    }

    # Step 5 & 6: Decision logic with precedence
    checks = [fin001_check, fin003_check, fin008_check]

    # Duplicates always refuse
    if not fin008_passed:
        decision, decided_by = "refused", "FIN-008"
    # Then deadline
    elif not fin003_passed:
        decision, decided_by = "refused", "FIN-003"
    # Then meal limit and uncertainty: if everything passes, approve; otherwise manager review
    elif fin001_passed:
        decision, decided_by = "approved", "AUTO-001"
    else:
        decision, decided_by = "manager_review", ""

    # Step 7: Return decision dict
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks,
    }
