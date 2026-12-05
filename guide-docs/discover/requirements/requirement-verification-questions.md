# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should we include or exclude the leading/trailing blank lines between rules?

**A.** Strip all leading and trailing whitespace from each rule's text  
**B.** Keep one blank line before and after for readability  
**C.** Keep the exact spacing from the handbook  
**D.** Other (please describe)

**Recommended:** A - Strip all leading and trailing whitespace  
**Reason:** The test checks that FIN-001's text contains "2,500" and not "FIN-003", which suggests clean text boundaries without extra whitespace.

[Answer]: A - Strip all leading and trailing whitespace from each rule's text

---

## Question 2: Score calculation edge cases
If Chroma returns a distance greater than 1 (which shouldn't happen with cosine distance, but could with numerical errors), should we:

**A.** Clamp the score to 0 (never negative)  
**B.** Raise an error  
**C.** Log a warning and clamp to 0  
**D.** Other (please describe)

**Recommended:** A - Clamp the score to 0  
**Reason:** The requirement states "kept between 0 and 1", which implies silent clamping for robustness.

[Answer]: A - Clamp the score to 0 (never negative)

---

## Question 3: Rule ID matching in found_rule_ids()
Should the regex match rule IDs that are:

**A.** Only standalone words with word boundaries (e.g., "FIN-001" but not "xFIN-001x")  
**B.** Anywhere in the text, even if adjacent to other characters  
**C.** Case-sensitive only (FIN-001 but not fin-001)  
**D.** Other (please describe)

**Recommended:** A - Only standalone words with word boundaries  
**Reason:** The given RULE_ID pattern is `r"\b[A-Z]+-\d{3}\b"` which uses word boundaries, and the test shows "FIN-099" being found in natural text like "Per FIN-099 and FIN-001".

[Answer]: A - Only standalone words with word boundaries (e.g., "FIN-001" but not "xFIN-001x")

---

## Question 4: Duplicate rule IDs in reply
If a reply mentions the same rule ID multiple times (e.g., "FIN-001 covers meals (FIN-001)"), should found_rule_ids():

**A.** Return it only once, at the position of its first mention  
**B.** Return it multiple times  
**C.** Return it once, at the position of its last mention  
**D.** Other (please describe)

**Recommended:** A - Return it only once, at the position of its first mention  
**Reason:** The test expects `["FIN-001"]` not `["FIN-001", "FIN-001"]`, and the docstring says "in the order the reply first names them".

[Answer]: A - Return it only once, at the position of its first mention

---

## Assumptions

1. **Handbook structure**: The handbook has exactly 12 rules following the pattern `### **RULE-ID Title**` (e.g., `### **FIN-001 Meals**`), and no other headings match this pattern.

2. **ChromaDB behavior**: The collection's `query()` method returns results with a `distances` field containing cosine distances for each result.

3. **Empty results**: If the index is empty or no passages are found, `search()` returns an empty list rather than raising an error.

4. **Rule order preservation**: `split_into_rules()` returns rules in the order they appear in the handbook (top to bottom).

5. **Search result count**: ChromaDB may return fewer than TOP_K results if the collection has fewer documents, which is acceptable.

6. **Metadata fields**: The passages in ChromaDB already have all required metadata fields (rule_id, title, text, source) from the indexing process.
