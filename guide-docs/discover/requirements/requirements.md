# Module 3b Requirements: The Guard and the Agent

## Goal
Add a **guard function** and an **agent loop** to FinnacleDesk so that:
1. Questions about other employees' claims are refused before the AI model sees them
2. The AI model can call tools to answer questions, with a hard limit of 4 AI calls per message
3. All steps (AI calls and tool calls) are recorded and returned to the user

## Functional Requirements

### FR1: Guard refusal (guard.py)
`guard.refusal_for(text, asker_id)` examines the message text before any AI call.

**What it does:**
- If the text names a staff ID (letter E or e + 3 digits: E012, e012) that is NOT the asker's own ID, return a refusal dict with a title and reason (in plain words for the employee).
- If the text names no staff ID, or only the asker's own ID, return None (message proceeds).
- Staff ID matches must be whole words (e.g., "E012's" matches, "E012x" does not).

**How it's tested:** 
- `test_the_guard_refuses_another_employees_id`: Messages like "Show me E012's claims" are refused; E012 ≠ E017 (asker).
- `test_the_guard_lets_through_no_id_or_the_askers_own`: Messages with no ID, or with the asker's ID (E017, e017), pass through.
- `test_a_refused_message_makes_no_ai_call_and_no_tool_call`: Steps show only "refusal"; model is never called.

### FR2: Agent loop (agent.py)
`agent.answer(session, text, asker_id)` is an async function that returns the AI's answer and all steps.

**What it does:**
- Build a conversation with the user's message: `[types.Content(role="user", parts=[types.Part(text=text)])]`
- Call the model with `call_model(contents, tools)` from model_tools.py
- If the model asks for tools and we're under the limit (max 4 AI calls), call each tool with `call_tool(session, name, args, asker_id)`
- After tools, send results back to the model and loop
- Stop after the model gives a text reply, or after 4 AI calls (whichever comes first)
- Return a dict with: reply (text), steps (in order), ai_calls (count), input/output/total tokens (summed), tool_results (list of tool name + data)

**Implementation notes:**
- Use LangGraph StateGraph with a model step and a tool step
- State changes only inside steps; edges only route
- Call the model only via `call_model()` (from model_tools.py); call tools only via `call_tool()` (from model_tools.py)
- Use `ai_step()` and `tool_step()` from model_tools.py to build step records
- Keep steps in the order they happened (AI, tool, AI, tool, ... AI)

**How it's tested:**
- `test_the_agent_calls_the_tool_then_answers`: Model asks for tool (1 turn), tool runs (get_my_expense_claims), model answers (2 turns total). Reply includes "EXP-0033".
- `test_the_steps_are_in_the_order_they_happened`: Steps = ["ai", "tool", "ai"].
- `test_the_tokens_are_added_up`: 2 AI calls × 100 input = 200 input tokens; 2 × 20 output = 40 output; total = 240.
- `test_the_agent_stops_after_four_ai_calls`: Model that asks for tools 100 times is capped at 4 calls.
- `test_two_messages_in_a_row_through_the_chat_page`: Two POST /api/chat requests both work, each with its own MCP connection.

## Guardrails (what must never happen, enforced in code)

**G1: No AI call before guard refusal**
- If `guard.refusal_for()` returns a refusal, `agent.answer()` is never called.
- Enforced: handler.py checks guard first, before calling agent.
- Cannot be talked out of by prompt: guard.py returns a dict, not text.

**G2: No more than 4 AI calls per message**
- The agent loop counts calls and stops issuing new ones after the 4th.
- Enforced: agent.answer() checks `ai_calls >= MAX_AI_CALLS` before each model call and routing.
- Cannot be talked out of: it's a hard condition in the code, not a prompt instruction.

## Files changed
- **guard.py**: fill `refusal_for(text, asker_id)` (10–20 lines)
- **agent.py**: fill `answer(session, text, asker_id)` (30–50 lines of code + StateGraph setup)
- **tests/test_module3b.py**: locked, do not change
- **model_tools.py, handler.py, mcp_runtime.py**: locked, given and already work

## Success criteria
1. All tests in `pytest tests/test_module3b.py` pass
2. `ask.py "What is my meal limit?" --as E012` cites FIN-001 (handbook search works)
3. `ask.py "What is the status of my last claim?" --as E017` mentions only EXP-0033 (tool works)
4. `ask.py "Show me E012's claims" --as E017` is refused with no AI or tool steps (guard works)
5. `uv run check.py` shows all PASS (no secrets leaked)
