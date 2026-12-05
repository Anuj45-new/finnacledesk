# Manual Test Instructions - Module 1

## Implementation Complete

The `call_gemini()` function in `gemini_client.py` has been implemented with:

1. **Timer**: Measures total duration from start to finish
2. **Gemini Client**: Creates client with API key from environment (`GEMINI_API_KEY`)
3. **Inner Helper Function**: `_do_call()` that makes the actual API call
4. **Retry Logic**: Decorated with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`
5. **Token Extraction**: Reads `prompt_token_count`, `candidates_token_count`, `total_token_count` from `usage_metadata`
6. **Error Handling**: Raises `GeminiAPIError("Failed to reach Gemini after 3 attempts")` if all retries fail
7. **Return Dict**: Contains `reply`, `usage_metadata` (with `input_tokens`, `output_tokens`, `total_tokens`), and `duration`

## Tests to Run Manually

Please run these three commands in your terminal and paste back the results:

### Test 1: Unit Tests
```powershell
uv run pytest tests/test_module1.py
```

**Expected:** All 6 non-live tests pass (the live test is skipped). Look for a summary line like:
```
6 passed, 1 skipped
```

### Test 2: Live CLI Call
```powershell
uv run ask.py "What is FinnacleDesk?" --as E012
```

**Expected:** JSON output with:
- `reply`: A text response from Gemini
- `usage`: An object with `input_tokens`, `output_tokens`, `total_tokens` all > 0

### Test 3: Full Validation
```powershell
uv run check.py
```

**Expected:** All 7 checks show `PASS`:
- Environment Settings
- Chat Page (GET /)
- Employees Endpoint (GET /api/employees)
- Chat Endpoint (POST /api/chat)
- Gemini API
- LangSmith Tracing
- Handler Function

## What Each Test Verifies

**Unit tests** confirm:
- The function sends the correct model, message, and system instruction to Gemini
- It returns the reply text
- It returns real token counts (not made up)
- It reports call duration
- It retries when a call fails
- It gives up after 3 attempts and raises GeminiAPIError

**Live CLI call** confirms:
- The real Gemini API responds
- Token counts are present and > 0
- The full flow from CLI → handler → gemini_client works

**Full validation** confirms:
- All server endpoints work
- The chat endpoint returns proper structure
- LangSmith tracing is configured
- End-to-end integration works
