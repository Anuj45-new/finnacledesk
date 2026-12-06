# Module 3b Code Generation Plan

## guard.py

- [x] Import `re` for regex
- [x] Define the staff ID pattern: `[Ee]\d{3}` with word boundaries
- [x] Extract asker's ID in uppercase: `asker_id.upper()`
- [x] Find all staff IDs in text (case-insensitive) using `re.findall()`
- [x] For each ID found, compare uppercase version to asker's uppercase ID
- [x] If any ID ≠ asker's ID, return `{"title": "Cannot access another employee's data", "reason": "..."}`
- [x] Otherwise return `None`
- [x] Reason is clear and plain: "I can only help with your own expense claims and FinWorks policies. To ask about another employee's claims, contact the Finance team."

## agent.py

- [x] Import from langgraph: `StateGraph`, `START`, `END`
- [x] Import from typing: `TypedDict`
- [x] Import from google.genai: `types`
- [x] Import from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define AgentState TypedDict with: contents, ai_calls, tool_results, reply, steps, input_tokens, output_tokens, total_tokens
- [x] Define `_model_step(state, session, tools)`: call model, append content, increment counter, append ai_step
- [x] Define `_tool_step(state, session, asker_id)`: call each tool with asker_id, collect results, append tool_reply to contents, append tool_steps
- [x] Define `should_continue(state)`: return "tools" if model asked for tools AND ai_calls < MAX_AI_CALLS, else END
- [x] Create StateGraph, add nodes and edges
- [x] In `answer()`: get tools from session, initialize state with user message, run graph, build result dict
- [x] Extract final reply from model Content (text parts, skip thoughts)
- [x] Sum tokens from all ai_calls
- [x] Return dict with reply, steps, ai_calls, tokens, tool_results

