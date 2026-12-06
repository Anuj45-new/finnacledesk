# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer finance questions using the company handbook instead of Gemini's general knowledge. The desk must find relevant handbook rules, pass them to Gemini as context, and show only the rules that were actually found as sources—never showing hallucinated rule IDs.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** `split_into_rules(text)` extracts exactly 12 rules from the cleaned handbook text, returning a list of dicts.

**Each dict contains:**
- `rule_id`: The rule's ID (e.g., "FIN-001")
- `title`: The rule's title (e.g., "Meals")
- `text`: The rule's content from heading end to next heading start, with leading/trailing whitespace stripped
- `full_content`: The embedded text, formatted as `"{rule_id} {title}\n\n{text}"`

**How it works:** Uses the given `RULE_ID_PATTERN` regex (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`) to find each heading. A rule's text spans from after its heading to the start of the next heading (or end of file).

**Test:** Test file verifies 12 rules are found with unique IDs, and that FIN-001's text contains "2,500" but not "FIN-003" (proving proper text boundaries).

---

### FR2: Search for relevant passages by meaning
**What:** `search(question)` returns the TOP_K (5) most relevant handbook passages, ranked by semantic similarity.

**Each passage contains:**
- All metadata from the index: `rule_id`, `title`, `text`, `source`
- `score`: Relevance score from 0 to 1, calculated as `1 - cosine_distance`, clamped to [0, 1]

**How it works:** 
1. Calls `embed_question(question)` to get the question's vector (using Gemini with RETRIEVAL_QUERY task)
2. Calls `open_collection()` to get the ChromaDB collection (raises FileNotFoundError if index doesn't exist)
3. Queries the collection with the question vector, requesting TOP_K results
4. For each result, extracts metadata and calculates score from distance
5. Returns passages sorted best-first (highest score first)

**Error handling:** If the index doesn't exist, `open_collection()` raises FileNotFoundError. Handler.py's existing try-catch (line ~123-130) catches this and continues without passages, so the desk still works but uses Gemini's general knowledge instead of the handbook.

**Test:** Test file verifies that the closest passage comes first, all scores are in [0, 1], and passages have all required fields.

---

### FR3: Filter out hallucinated rule IDs
**What:** `found_rule_ids(reply, passages)` returns only the rule IDs that both (a) appear in Gemini's reply AND (b) were actually found by the search.

**Returns:** List of rule IDs in the order they first appear in the reply, with no duplicates.

**How it works:**
1. Uses the given `RULE_ID` regex (`\b[A-Z]+-\d{3}\b`) to find all rule IDs mentioned in the reply
2. Builds a set of rule IDs that were actually in the search results
3. Returns IDs in reply order, keeping only those in the search results, with duplicates removed

**Test:** Test file verifies that when Gemini's reply mentions "FIN-099 and FIN-001", and only FIN-001 was in the search results, the function returns `["FIN-001"]` only.

## Guardrails

### G1: Never show fabricated sources
**Risk:** Gemini may hallucinate rule IDs (e.g., FIN-099) that don't exist in the handbook.

**Enforcement:** `found_rule_ids()` acts as a filter—it only returns IDs that exist in the passages list from the search. Handler.py uses this filtered list to build citations.

**Test:** Success criterion #4 verifies that asking about "FIN-099" shows no citation for it.

---

### G2: Preserve text boundaries between rules
**Risk:** A parsing bug could include one rule's text in another rule's passage, causing wrong information to appear as a source.

**Enforcement:** `split_into_rules()` uses regex to find heading positions, then slices text from the end of one heading to the start of the next.

**Test:** Test file verifies FIN-001's text does not contain "FIN-003", proving rules don't leak into each other.

---

### G3: Maintain semantic search accuracy
**Risk:** Incorrect score calculation or sorting could return irrelevant passages.

**Enforcement:** 
- Use cosine distance (already configured in ChromaDB collection metadata)
- Calculate score as `1 - distance`, which gives higher scores for closer matches
- Clamp score to [0, 1] to handle numerical edge cases
- ChromaDB's query returns results best-first by default

**Test:** Test file verifies that with a fake embedder pointing at FIN-003, that rule scores > 0.99 and comes first.

## Testing

1. **Unit tests** (`uv run pytest tests/test_module2.py`): Test all three functions with fake data, no API key needed
   - 12 rules are extracted with correct structure
   - Search returns passages with correct scores, best-first
   - Only real rule IDs are kept

2. **Integration test** (`uv run build_index.py`): Build the full index and verify "Rules indexed: 12" appears

3. **End-to-end tests** via CLI:
   - Meal question cites FIN-001 correctly
   - Made-up FIN-099 never appears as a source

4. **Code quality** (`uv run check.py`): All checks pass
