# Module 4 Code Generation Plan

## Steps

- [x] Step 1: Import required modules (claims_store for normalise_vendor, datetime for date parsing)
- [x] Step 2: Build the duplicate-check set from earlier_claims (normalised vendor + date pairs)
- [x] Step 3: Implement FIN-001 check (meal limit by grade) with full check dict
- [x] Step 4: Implement FIN-003 check (30-day deadline) with full check dict
- [x] Step 5: Implement FIN-008 check (no duplicates) with full check dict
- [x] Step 6: Collect all three checks and apply decision logic (precedence rules)
- [x] Step 7: Return decision dict with all three checks
- [x] Step 8: Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass
- [ ] Step 9: Run `uv run pytest` and verify all tests pass (including earlier modules)
- [ ] Step 10: Manual test with `uv run ask.py --receipt receipts/RC-14.png --as E012` and confirm
- [ ] Step 11: Manual test `uv run ask.py "Yes, file it" --as E012` and verify "Approved automatically (AUTO-001)"
- [ ] Step 12: Run `uv run check.py` and verify all checks pass
