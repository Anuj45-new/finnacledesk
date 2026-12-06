# Code Generation Plan - Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading positions
- [x] Store matches as a list to access positions
- [x] Loop through matches with index to determine text boundaries
- [x] For each rule, slice text from end of heading line to start of next heading (or end for last rule)
- [x] Extract rule_id from match.group(1), title from match.group(2)
- [x] Strip whitespace from sliced text
- [x] Build full_content string: `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with all 4 fields to results list
- [x] Return the list of rule dicts

**Why this works:** The regex matches the heading pattern, giving us both the extracted data (rule_id, title via groups) and the position (match.end() tells us where the heading ends). By comparing positions of consecutive matches, we know where each rule's text stops.

---

## Step 2: Implement search() in handbook_search.py
- [x] Call `query_vector = embed_question(question)` to get the question's embedding
- [x] Call `collection = open_collection()` to get the ChromaDB collection
- [x] Call `results = collection.query(query_embeddings=[query_vector], n_results=TOP_K)`
- [x] Extract parallel lists from results: `ids`, `metadatas`, `distances`
- [x] Initialize empty passages list
- [x] Loop through indices from 0 to len(ids[0])
- [x] For each index, extract: id from ids[0][i], metadata from metadatas[0][i], distance from distances[0][i]
- [x] Calculate score: `score = 1.0 - distance`, then clamp with `max(0.0, min(1.0, score))`
- [x] Build passage dict: spread metadata fields, add score field
- [x] Append passage to passages list
- [x] Return passages (already sorted best-first by ChromaDB)

**Why this works:** ChromaDB's query() returns results as nested lists (batch structure). We access [0] to get the first (only) query's results. The cosine distance is smallest for the best match, so 1 - distance gives us a similarity score where higher is better. Clamping ensures the score stays in [0, 1] even with numerical edge cases.

---

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply in order
- [x] Build set of valid rule IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Initialize empty result list and seen set for deduplication
- [x] Loop through the found IDs from findall()
- [x] For each ID, check if it's in valid_ids and not in seen set
- [x] If both conditions pass, append to result list and add to seen set
- [x] Return the filtered result list

**Why this works:** The findall() gives us IDs in reply order. By checking against the passages set, we filter out hallucinated IDs. The seen set prevents duplicates while preserving first-mention order.

---

## Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all non-live tests pass
- [x] Check output shows "passed" for all 7 tests, 1 skipped

---

## Step 5: Build index
- [x] Run `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"

---

## Step 6: Test via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response cites FIN-001 in the citations section
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099

---

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass

---

## Implementation Notes

**ChromaDB query result structure:**
```python
{
    'ids': [['id1', 'id2', ...]],           # Nested: [0] for first query
    'distances': [[0.1, 0.3, ...]],         # Nested: [0] for first query
    'metadatas': [[{...}, {...}, ...]],     # Nested: [0] for first query
    'documents': [[...]]                     # Not needed
}
```

**Text slicing for rules:**
- Heading ends at `match.end()` (position after the matched heading line)
- Next rule starts at `next_match.start()` (position of next heading)
- Last rule goes to end of text
- Use `text[start:end].strip()` to get clean text

**Score clamping:**
```python
score = max(0.0, min(1.0, 1.0 - distance))
```
This ensures: if distance > 1 → score = 0, if distance < 0 → score = 1, otherwise 1 - distance.
