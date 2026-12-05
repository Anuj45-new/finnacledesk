# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**Change:** Fill the body of `call_gemini(message_text, system_instruction)`

**What it will do:**
- Create a Gemini client with the API key from the environment
- Define an inner helper function that calls `client.models.generate_content()` with the model name, message, and system instruction config
- Decorate the helper with tenacity's `@retry` to handle up to 3 attempts with exponential backoff
- Measure the total duration from start to finish (including retries)
- Extract the reply text (or "" if none) and the three token counts from the response
- Return a dict with `reply`, `usage_metadata`, and `duration`
- If all retries fail, catch the final exception and raise `GeminiAPIError`

**Why this approach:** 
- The outer `call_gemini()` already has `@traceable`, so we put `@retry` on an inner helper to avoid decorator conflicts
- Measuring time around the whole operation (including retries) gives an honest picture of how long the desk waited
- Reading token counts from `usage_metadata` ensures LangSmith's cost calculation is accurate

## Tests to Write

No new test files. The locked `tests/test_module1.py` already has six tests that cover:
- Sending the right model, message, and instruction to Gemini
- Returning the reply text
- Returning the real token counts from usage_metadata
- Reporting call duration
- Retrying once when a call fails
- Giving up after 3 attempts and raising GeminiAPIError

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` (all 6 non-live tests must pass)
2. **Live CLI call:** `uv run ask.py "What is FinnacleDesk?" --as E012` (must print reply and usage with token counts > 0)
3. **Full validation:** `uv run check.py` (all 7 checks must pass)
4. **Chat route test:** `POST /api/chat` via TestClient to confirm the full flow works

## What We Will Not Do

- Change any given files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or the locked test file
- Add logging inside `call_gemini()` (the existing logger config is sufficient)
- Modify the `@traceable` decorator or its parameters
- Change library versions in `pyproject.toml`
- Handle conversation history (Module 3's scope)
- Support image inputs (not in Module 1)
