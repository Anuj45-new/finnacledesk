# Module 5: Code Generation Plan

## Implementation Steps

### Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` modules at the top of `links.py`
- [x] In `sign()`, encode the payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC using SHA256: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the hexadecimal digest: `.hexdigest()`
- [x] Return the hex string (automatically lowercase)
- [x] Verify: should return exactly 64 lowercase hex characters

### Step 2: Implement make_token()
- [x] Join the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Append signature as fourth part: `f"{payload}.{signature}"`
- [x] Return the complete token (should have exactly 3 dots)

### Step 3: Implement check_token()
- [x] Import `re` module for regex pattern matching
- [x] Strip whitespace from token: `token.strip()`
- [x] Split token by dots: `parts = token.split('.')`
- [x] Check structure: must have exactly 4 parts, else return `("invalid", "", "")`
- [x] Unpack parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id: must match `^EXP-\d+$`, else return `("invalid", "", "")`
- [x] Validate decision: must be "approve" or "reject", else return `("invalid", "", "")`
- [x] Validate expiry_str: must be 1-12 digits, else return `("invalid", "", "")`
- [x] Validate signature: must be exactly 64 hex characters `^[0-9a-f]{64}$`, else return `("invalid", "", "")`
- [x] Parse expiry to int: `expiry = int(expiry_str)`
- [x] Recompute signature: `expected = sign(f"{claim_id}.{decision}.{expiry}", key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected)` (never `==`)
- [x] If signatures don't match: return `("invalid", "", "")`
- [x] Check expiry: if `now >= expiry`, return `("expired", claim_id, decision)`
- [x] All checks passed: return `("ok", claim_id, decision)`

### Step 4: Implement record_decision()
- [x] Execute UPDATE with WHERE clause checking both claim_id and status
- [x] SQL: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Parameters: `(new_status, claim_id)`
- [x] Execute: `cursor = conn.execute(sql, params)`
- [x] Check row count: `cursor.rowcount`
- [x] Return `True` if rowcount == 1 (first click), `False` if rowcount == 0 (already decided)
- [x] Do not call `conn.commit()` (caller manages transaction)

### Step 5: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all 9 tests pass
- [x] Run `uv run pytest` and verify all tests (including earlier modules) pass
- [x] Run `uv run check.py` and verify all checks pass

### Step 6: Integration testing
- [x] Run `uv run approvals.py list` to verify a waiting claim with links appears
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"
