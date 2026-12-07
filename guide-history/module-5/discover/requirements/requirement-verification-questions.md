# Module 5: Requirement Verification Questions

Before writing the requirements document, I need to clarify a few details to ensure the implementation matches your expectations.

## Question 1: Signature encoding
When creating the HMAC-SHA256 signature in `sign()`, should the payload string be encoded as UTF-8 before hashing?

A. Yes, encode as UTF-8 (most common practice)
B. Use ASCII encoding
C. Use a different encoding
D. Other (please describe)

**Recommended:** A
**Why:** The docstring says "as UTF-8" and this is the standard practice for HMAC operations on text.

[Answer]: A

---

## Question 2: Token validation - claim ID format
In `check_token()`, when validating the token form, should I strictly check that claim IDs match the pattern `EXP-\d+` (letters EXP, hyphen, then digits only)?

A. Yes, enforce the EXP-\d+ pattern strictly
B. Accept any non-empty claim ID as long as other parts are valid
C. Only check that claim_id doesn't contain dots (since dots are separators)
D. Other (please describe)

**Recommended:** A
**Why:** The docstring explicitly says "claim IDs look like EXP-0035", and the tests use this pattern.

[Answer]: A

---

## Question 3: Token validation - expiry timestamp
When checking if a token is expired, the comparison is "now is at or after the expiry". This means if now equals expiry exactly, the token is expired. Correct?

A. Yes, now >= expiry means expired
B. No, only now > expiry means expired
C. Other (please describe)

**Recommended:** A
**Why:** The docstring says "now is at or after the expiry" and test_an_expired_link_is_refused confirms this with `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`.

[Answer]: A

---

## Question 4: record_decision return value and row count
In `record_decision()`, when the guarded UPDATE runs, should I check `cursor.rowcount` to determine if exactly 1 row was updated (meaning first click) versus 0 rows (meaning already decided)?

A. Yes, check rowcount: 1 means first click (return True), 0 means already decided (return False)
B. Use a different approach
C. Other (please describe)

**Recommended:** A
**Why:** The docstring says "The row count says whether it changed a row: 1 means this click was first; 0 means someone already decided."

[Answer]: A

---

## Question 5: Token validation - expiry digits length
The TOKEN_PATTERN in approvals.py allows 1-12 digits for the expiry: `\d{1,12}`. Should `check_token()` enforce this same constraint (1-12 digits only)?

A. Yes, enforce 1-12 digits for expiry
B. Accept any number of digits as long as it parses to an integer
C. Other (please describe)

**Recommended:** A
**Why:** Following the pattern in approvals.py ensures consistency, and 12 digits covers timestamps well into the future (year 5138).

[Answer]: A

---

## Question 6: Assumptions
Here are my assumptions for this module. Please confirm or correct:

**Assumption A:** The signature must be exactly 64 lowercase hexadecimal characters (0-9, a-f). No uppercase, no shorter, no longer.

**Assumption B:** The decision must be exactly "approve" or "reject" (lowercase). No other values are valid.

**Assumption C:** When `check_token()` returns "invalid", both claim_id and decision should be empty strings "". When it returns "expired", it should return the actual claim_id and decision from the token.

**Assumption D:** `record_decision()` should update both the `status` column (to the new_status parameter) and the `decided_by` column (to the literal string 'manager').

**Assumption E:** The payload for signing is the three parts joined with dots, e.g., "EXP-0035.approve.1795755245", with no trailing dot.

Are these assumptions correct?

[Answer]: Yes

---

