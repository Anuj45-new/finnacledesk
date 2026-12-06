"""Verify the implementation works without pytest."""
from datetime import date
from claim_rules import decide_claim

RULES = {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
TODAY = date(2026, 12, 9)

def test_basic():
    """Test a claim that passes all three rules."""
    claim = {
        "employee_id": "E012",
        "grade": "3",
        "vendor": "Cafe Aroma",
        "expense_date": "2026-12-07",
        "amount": 1200,
    }
    result = decide_claim(claim, RULES, [], TODAY)
    
    print("Test: Basic claim that passes all three rules")
    print(f"  Decision: {result['decision']}")
    print(f"  Decided by: {result['decided_by']}")
    print(f"  Checks: {len(result['checks'])}")
    for check in result["checks"]:
        print(f"    - {check['rule_id']}: {check['passed']} ({check['checked']})")
    
    assert result["decision"] == "approved", f"Expected approved, got {result['decision']}"
    assert result["decided_by"] == "AUTO-001", f"Expected AUTO-001, got {result['decided_by']}"
    assert len(result["checks"]) == 3, f"Expected 3 checks, got {len(result['checks'])}"
    print("  ✓ PASS\n")

def test_duplicate():
    """Test a duplicate claim."""
    claim = {
        "employee_id": "E012",
        "grade": "3",
        "vendor": "Cafe  Aroma ",
        "expense_date": "2026-12-07",
        "amount": 1200,
    }
    earlier = [{"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}]
    result = decide_claim(claim, RULES, earlier, TODAY)
    
    print("Test: Duplicate claim (normalized vendor)")
    print(f"  Decision: {result['decision']}")
    print(f"  Decided by: {result['decided_by']}")
    for check in result["checks"]:
        if check["rule_id"] == "FIN-008":
            print(f"    - {check['rule_id']}: {check['passed']} ({check['checked']})")
    
    assert result["decision"] == "refused", f"Expected refused, got {result['decision']}"
    assert result["decided_by"] == "FIN-008", f"Expected FIN-008, got {result['decided_by']}"
    print("  ✓ PASS\n")

def test_over_limit():
    """Test a claim over the meal limit."""
    claim = {
        "employee_id": "E012",
        "grade": "3",
        "vendor": "Cafe Aroma",
        "expense_date": "2026-12-07",
        "amount": 2501,
    }
    result = decide_claim(claim, RULES, [], TODAY)
    
    print("Test: Claim over meal limit (₹2501 > ₹2500)")
    print(f"  Decision: {result['decision']}")
    print(f"  Decided by: {result['decided_by']}")
    for check in result["checks"]:
        if check["rule_id"] == "FIN-001":
            print(f"    - {check['rule_id']}: {check['passed']} ({check['checked']})")
    
    assert result["decision"] == "manager_review", f"Expected manager_review, got {result['decision']}"
    assert result["decided_by"] == "", f"Expected empty decided_by, got {result['decided_by']}"
    print("  ✓ PASS\n")

def test_expired():
    """Test an expired claim (31 days old)."""
    claim = {
        "employee_id": "E012",
        "grade": "3",
        "vendor": "Cafe Aroma",
        "expense_date": "2026-11-08",
        "amount": 1200,
    }
    result = decide_claim(claim, RULES, [], TODAY)
    
    print("Test: Expired claim (31 days old)")
    print(f"  Decision: {result['decision']}")
    print(f"  Decided by: {result['decided_by']}")
    for check in result["checks"]:
        if check["rule_id"] == "FIN-003":
            print(f"    - {check['rule_id']}: {check['passed']} ({check['checked']})")
    
    assert result["decision"] == "refused", f"Expected refused, got {result['decision']}"
    assert result["decided_by"] == "FIN-003", f"Expected FIN-003, got {result['decided_by']}"
    print("  ✓ PASS\n")

if __name__ == "__main__":
    print("=" * 70)
    print("Verifying decide_claim() implementation")
    print("=" * 70 + "\n")
    
    try:
        test_basic()
        test_duplicate()
        test_over_limit()
        test_expired()
        print("=" * 70)
        print("All manual verification tests passed!")
        print("=" * 70)
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
