# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text: str) -> list[dict]`

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Slice text from end of current heading to start of next heading (or end of text for last rule)
- Strip whitespace from each rule's text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, full_content

**No other changes to this file:** Keep all existing functions (download, clean, embed, build_index, main) unchanged.

---

### 2. `handbook_search.py`
**Functions to implement:** `search(question: str)` and `found_rule_ids(reply: str, passages: List[dict])`

**Changes for `search()`:**
- Call `embed_question(question)` to get query vector
- Call `open_collection()` to get ChromaDB collection
- Use `collection.query(query_embeddings=[vector], n_results=TOP_K)` to get results
- Extract passages from results: iterate through ids, metadatas, and distances in parallel
- For each passage: calculate `score = max(0.0, min(1.0, 1.0 - distance))`
- Build dict with metadata fields (rule_id, title, text, source) plus score
- Return list of passage dicts (already sorted best-first by ChromaDB)

**Changes for `found_rule_ids()`:**
- Use `RULE_ID.findall(reply)` to get all rule IDs mentioned in reply, in order
- Build set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Filter and deduplicate: iterate through found IDs, keep only those in passages set, skip duplicates
- Return filtered list preserving reply order

**No other changes to this file:** Keep all existing functions and helpers (open_collection, embed_question, constants) unchanged.

---

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module2.py` already covers all requirements:
- `test_the_handbook_splits_into_its_12_rules()` - verifies split_into_rules() returns 12 rules with unique IDs
- `test_each_rule_has_its_id_title_and_text()` - verifies FIN-001 structure and text boundaries
- `test_the_closest_rule_comes_first()` - verifies search() returns best match first with correct score
- `test_passages_are_best_first_with_all_their_fields()` - verifies search() sorting and score range
- `test_only_rule_ids_the_search_found_are_kept()` - verifies found_rule_ids() filters correctly
- `test_a_made_up_rule_is_never_shown_as_a_source()` - verifies end-to-end filtering in handler

**Test execution order:**
1. Run unit tests: `uv run pytest tests/test_module2.py`
2. Build full index: `uv run build_index.py`
3. Test via CLI: `uv run ask.py` with meal question and FIN-099 question
4. Code quality: `uv run check.py`

---

## What We Will NOT Do

1. **Not changing given helpers:** `open_collection()`, `embed_question()`, download, embedding, storing in ChromaDB
2. **Not modifying handler.py:** Already uses search() and found_rule_ids() correctly
3. **Not changing main.py or ui/:** UI already displays citations properly
4. **Not modifying test file:** `tests/test_module2.py` is locked
5. **Not adding new dependencies:** chromadb==1.5.9 is already pinned correctly
6. **Not changing .env or keys:** Keys stay in .env, never printed
7. **Not adding error handling in search():** Let FileNotFoundError propagate to handler's existing try-catch

---

## Verification Steps

After implementation:
1. ✓ All unit tests pass (8 tests, 1 skipped live test)
2. ✓ Index builds successfully with "Rules indexed: 12"
3. ✓ Meal question cites FIN-001 correctly
4. ✓ FIN-099 question shows no citation for the made-up rule
5. ✓ All check.py validations pass
