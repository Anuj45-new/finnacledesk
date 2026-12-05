# Requirements - Module 1: The Gemini Call

## Goal

Implement the `call_gemini(message_text, system_instruction)` function in `gemini_client.py` so FinnacleDesk can reliably send questions to Google's Gemini AI and report exactly what each answer costs in tokens.

## Functional Requirements

### FR1: Send Question to Gemini
The function must send the user's message and system instruction to Gemini using the Google GenAI SDK. It calls `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client, then `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini who it is)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction reach Gemini.

### FR2: Return Reply and Real Token Counts
The function must return a dict with three keys:
- `reply`: the text of Gemini's answer (empty string "" if the response has no text)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens`, read from the response's `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, `usage_metadata.total_token_count`
- `duration`: total seconds the call took (a float), including any retries and waits

LangSmith reads these token counts to calculate the cost of each call, so they must be the real numbers from Gemini's response, never estimated or made up.

**Test:** `test_it_returns_the_answer` checks the reply text. `test_it_returns_the_real_token_counts` checks the three token counts match Gemini's usage_metadata exactly. `test_it_reports_how_long_the_call_took` checks duration is a number >= 0.

### FR3: Retry Failed Calls
When `generate_content()` raises any exception, the function must try again, up to 3 attempts in all. Between attempts, it waits a little longer each time (exponential backoff: 1 second, then 2, then 4, using tenacity's `wait_exponential(multiplier=1, min=1, max=4)`).

If a later attempt succeeds, return normally. If all 3 attempts fail, raise `GeminiAPIError` with the message "Failed to reach Gemini after 3 attempts".

**Test:** `test_a_failure_is_retried` verifies that one failure triggers a second attempt that works. `test_it_gives_up_after_three_attempts` verifies that after 3 failures the function raises GeminiAPIError and stops (doesn't try a 4th time).

## Guardrails

### GR1: API Key Security
The API key is read from the environment variable `GEMINI_API_KEY` (which `.env` provides via `load_dotenv()` at the top of the file). The key must never be printed to the console, logged, or written into any file.

**Enforcement:** The code only reads `os.getenv("GEMINI_API_KEY")` and passes it directly to `genai.Client()`. At the Finish stage, we run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files to confirm no key was hardcoded.

### GR2: Preserve LangSmith Tracing
The `@traceable` decorator above `call_gemini()` sends each call to LangSmith with its model name, tokens, and cost. This line must not be changed or removed.

**Enforcement:** The code generation plan explicitly states the `@traceable` line stays as-is.

## How Requirements Are Tested

- **Unit tests:** `uv run pytest tests/test_module1.py` runs six tests with a fake Gemini client (no API key needed). All must pass.
- **Live call:** `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question to Gemini and prints the reply with token counts. The `usage` field must show three token counts > 0.
- **End-to-end check:** `uv run check.py` runs seven checks including calling `call_gemini()` with the real API and verifying the response structure. All seven must pass.
