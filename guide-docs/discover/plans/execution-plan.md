# Module 3b Execution Plan

## Overview
Build two functions in two files:
1. **guard.py**: `refusal_for(text, asker_id)` — detects other employee IDs in the text and returns a refusal, or None
2. **agent.py**: `answer(session, text, asker_id)` — a LangGraph StateGraph that loops between model calls and tool calls, stopping after 4 AI calls or when the model gives a final reply

## Work order

### 1. guard.py: `refusal_for(text, asker_id)` (10–20 lines)
**What to do:**
- Find all staff ID patterns in the text: letter E or e, followed by exactly 3 digits
- Use whole-word matching (e.g., "E012's" matches, "E012x" does not)
- If any ID is found and it is NOT the asker's own ID, return `{"title": "...", "reason": "..."}`
- If no ID is found, or only the asker's ID, return None
- Use regex with word boundaries to ensure whole-word match

**Tests it passes:**
- `test_the_guard_refuses_another_employees_id` (3 cases: E012, e012, E013)
- `test_the_guard_lets_through_no_id_or_the_askers_own` (3 cases: no ID, E017, e017)
- `test_a_refused_message_makes_no_ai_call_and_no_tool_call` (steps show only "refusal")

---

### 2. agent.py: `answer(session, text, asker_id)` (40–60 lines total, including StateGraph setup)
**What to do:**
- Define a state TypedDict with keys: contents (list of Content), ai_calls (int), tool_results (list), reply (str), steps (list), and token counters
- Create a LangGraph StateGraph with:
  - **model_step**: Call `call_model()` with current contents and tools; append model's content to contents; increment ai_calls; append `ai_step()` to steps; check if model asked for tools
  - **tool_step**: For each tool call from the model, call `call_tool()`; collect results; append `tool_reply()` to contents; append `tool_step()` for each call to steps
  - **routing edge**: After model_step, go to tool_step if the model asked for tools AND ai_calls < MAX_AI_CALLS; otherwise end. After tool_step, go back to model_step.
- Extract tools from the session with `list_tools(session)`
- Initialize state with the user's message
- Run the graph
- Build reply from the final model's text (if any); sum tokens over all calls; collect tool results
- Return the dict with reply, steps, ai_calls, tokens, tool_results

**Key details:**
- State changes only inside steps (nodes), not in edges
- The edge checks ai_calls < MAX_AI_CALLS to decide whether to loop back to the model
- Use `tool_reply()` to pack tool results for the model
- Use `ai_step()` and `tool_step()` to record each action
- Extract the reply from the final model Content's text parts (skip thoughts)
- Sum tokens: input = sum of input_tokens from each AI call, etc.
- tool_results = list of dicts with "name" and "data" keys

**Tests it passes:**
- `test_the_agent_calls_the_tool_then_answers` (tool_turns=1, reply includes "EXP-0033")
- `test_the_steps_are_in_the_order_they_happened` (["ai", "tool", "ai"])
- `test_the_tokens_are_added_up` (input=200, output=40, total=240 for 2 AI calls)
- `test_the_agent_stops_after_four_ai_calls` (capped at 4 calls)
- `test_two_messages_in_a_row_through_the_chat_page` (both POST requests succeed)

---

## What we will not do
- Conversation memory or question-asking (Module 4+)
- YAML allow-list for staff IDs (not part of this module)
- Tracing decorators inside the agent (let handler.py's @traceable wrap it)
- Changes to given files: model_tools.py, handler.py, mcp_runtime.py, tests/test_module3b.py

## Tests to pass
1. `uv run pytest tests/test_module3b.py` — all tests
2. `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` — refused, no AI/tool steps
5. `uv run check.py` — all PASS

