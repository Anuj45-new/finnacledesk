# Module 5: Execution Plan

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions with their implementations:
- `sign()` - HMAC-SHA256 signature generation
- `make_token()` - Token assembly
- `check_token()` - Token validation (form, signature, expiry)
- `record_decision()` - Database update with "first click wins"

**Order:** Implement in dependency order: `sign()` first (used by `make_token()`), then `make_token()` (used by tests), then `check_token()` and `record_decision()` (independent of each other).

## Tests to Write

No new test files needed. The module provides `tests/test_module5.py` (locked) which covers:
- Signature correctness and format
- Token structure and validation
- Changed character detection
- Wrong key detection
- Malformed token rejection
- Expiry logic
- "First click wins" logic
- Race condition prevention

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module5.py` - must pass all 9 tests
2. **Regression:** `uv run pytest` - all earlier modules' tests must still pass
3. **Integration:** `uv run approvals.py list` - verify claim with links appears
4. **Integration:** `uv run approvals.py decide "<link>"` - verify decision recording and idempotency
5. **Code quality:** `uv run check.py` - must pass all checks

## What We Will Not Do

- **No changes to given files:** `approvals.py`, `approval_pages.py`, `tests/test_module5.py` remain unchanged
- **No new features:** No additional validation, logging, or error handling beyond what the docstrings specify
- **No web testing:** Integration tests use terminal commands only; web pages tested manually by student
- **No extra test files:** The locked tests are sufficient unless a specific edge case needs coverage (not expected)

## Scope Boundaries

This module implements only the four functions in `links.py`. All other logic (key management, link generation, web pages, database schema) is already implemented in the given files and must not be modified.
