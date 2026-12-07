# Module 5: Requirements

## Goal
Implement four functions in `links.py` to create cryptographically signed approval/rejection links and enforce "first click wins" logic. This ensures managers' decisions cannot be forged, altered, or reversed.

## Functional Requirements

### FR1: Create HMAC-SHA256 signatures
`sign(payload, key)` creates a signature using HMAC-SHA256:
- Encode the payload string as UTF-8 before hashing
- Use the provided key (bytes)
- Return exactly 64 lowercase hexadecimal characters (0-9, a-f)

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the signature matches expected hash, differs for different inputs/keys, and contains only valid hex characters.

### FR2: Build signed tokens
`make_token(claim_id, decision, expires_at, key)` assembles a token with format `claim_id.decision.expires_at.signature`:
- Join the first three parts with dots: "EXP-0035.approve.1795755245"
- Create the signature by calling `sign()` on this joined string
- Append the signature as the fourth part
- Return the complete token with exactly 3 dots

**Test:** `test_a_good_link_works` verifies the token has the correct structure and passes validation.

### FR3: Validate tokens
`check_token(token, key, now)` returns `(outcome, claim_id, decision)`:

**Form validation** - outcome is "invalid" (return "", "") if:
- Claim ID doesn't match pattern `EXP-\d+` (letters EXP, hyphen, digits)
- Decision is not exactly "approve" or "reject"
- Expiry is not 1-12 digits
- Signature is not exactly 64 hexadecimal characters
- Token structure is not exactly 4 parts separated by dots

**Signature validation** - outcome is "invalid" (return "", "") if:
- Recomputing the signature on the first three parts doesn't match the token's signature
- Use `hmac.compare_digest()` for constant-time comparison (never `==`)

**Expiry validation** - outcome is "expired" (return actual claim_id, decision) if:
- now >= expires_at (at or after the expiry time means expired)

**Success** - outcome is "ok" (return actual claim_id, decision) if all checks pass.

**Tests:** 
- `test_a_changed_letter_is_refused` verifies any altered character is detected
- `test_a_link_signed_with_another_key_is_refused` verifies wrong keys fail
- `test_a_badly_formed_token_is_refused` verifies malformed tokens fail
- `test_an_expired_link_is_refused` verifies expiry logic (now >= expiry means expired)

### FR4: Record decisions with "first click wins"
`record_decision(conn, claim_id, new_status)` returns True if this click was first, False otherwise:
- Execute one UPDATE with WHERE clause: `claim_id = ? AND status = 'manager_review'`
- Update both `status` to new_status and `decided_by` to 'manager'
- Check `cursor.rowcount`: 1 means first click (return True), 0 means already decided (return False)
- Do not commit (approvals.py manages the transaction)

**Tests:**
- `test_the_first_click_records_the_decision` verifies the first click updates the database
- `test_a_second_click_changes_nothing` verifies a second click returns False and changes nothing
- `test_a_claim_that_is_not_waiting_is_never_changed` verifies non-waiting claims aren't touched

## Guardrails

### G1: Timing attack prevention
Signature comparisons must use `hmac.compare_digest()`, never `==`. This ensures comparison time doesn't reveal how many characters of a forged signature matched, preventing attackers from incrementally building valid signatures.

**Enforcement:** Code review before testing; any `==` comparison on signatures fails the checklist.

### G2: Race condition prevention
Two clicks at the same moment must not both succeed. The WHERE clause `status = 'manager_review'` ensures only one UPDATE can change the row. No separate read-then-write; the database's atomic UPDATE operation prevents races.

**Enforcement:** Code uses one UPDATE statement; `cursor.rowcount` determines success. Test `test_a_second_click_changes_nothing` runs sequentially but proves the logic.

### G3: Transaction boundary
`record_decision()` must not commit. The caller (approvals.py) manages the transaction to ensure the approval_requests table update and claims table update happen together.

**Enforcement:** The function contains no `conn.commit()` call. Checklist verification confirms this.

### G4: Secret key protection
The secret key in `data/approval.key` must never be printed, logged, or committed to version control.

**Enforcement:** 
- Change only `links.py` (key handling stays in approvals.py)
- Finish checklist runs key check: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`
- Verify `data/approval.key` is ignored: `git check-ignore data/approval.key` prints it

## Testing Strategy

**Unit tests:** `tests/test_module5.py` covers all four functions with locked tests that verify signature correctness, token format, validation logic, expiry handling, and "first click wins".

**Integration tests:** 
- `uv run approvals.py list` shows waiting claims with links
- `uv run approvals.py decide "<link>"` tests the full flow: token validation, database update, and idempotency

**Regression:** `uv run pytest` ensures earlier modules still pass.

**Code quality:** `uv run check.py` verifies style and correctness.
