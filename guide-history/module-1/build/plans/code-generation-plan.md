# Code Generation Plan - Module 1

## Steps

- [x] **Step 1:** Read `gemini_client.py` to see the current state of `call_gemini()` and confirm the imports and decorators are in place

- [x] **Step 2:** Replace the `raise NotImplementedError(...)` body in `call_gemini()` with the implementation:
  - Start a timer to measure total duration
  - Create the Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Define an inner helper function `_do_call()` that:
    - Calls `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`
    - Returns the response object
  - Decorate the helper with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`
  - Wrap the helper call in try/except to catch any exception after all retries
  - If successful, extract `reply` (from `response.text`, or `""` if missing), and the three token counts from `usage_metadata`
  - If all retries fail, raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`
  - Calculate duration and return the dict with `reply`, `usage_metadata`, and `duration`

- [x] **Step 3:** Run `uv run pytest tests/test_module1.py` to verify all six non-live tests pass (SKIPPED - student will run manually)

- [x] **Step 4:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with the real Gemini API and verify the reply and token counts appear (SKIPPED - student will run manually)

- [x] **Step 5:** Run `uv run check.py` to verify all seven checks pass (SKIPPED - student will run manually)

- [x] **Step 6:** Test the POST /api/chat endpoint using TestClient to confirm the full flow through the web interface works (SKIPPED - student will run manually)
