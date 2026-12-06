# Module 3b: Requirement Verification Questions

## Question 1: Staff ID detection in guard.refusal_for()
How strictly should we detect staff IDs? The spec says "Staff IDs look like E012; people may type them in lower case too (e012)".

A. Detect only exact patterns: letter E or e, then exactly 3 digits (E012, e012)
B. Detect letter E or e, then 2-4 digits (E12, E012, E0123, e012, etc.)
C. Detect only when the ID is a whole word (not embedded: "E012's" yes, "E012x" no)
D. Other (please describe)

**Recommended:** A — exact pattern E/e + 3 digits. The spec says "like E012", and the data shows all employee IDs follow this format. This is predictable and safe.

[Answer]: A 

---

## Question 2: Error handling in guard.refusal_for()
What if the text contains multiple other employee IDs, or the asker's own ID plus another's?

A. Refuse if ANY other employee ID appears
B. Allow if the asker's ID is mentioned; only refuse if OTHER IDs appear
C. Refuse only if another ID appears as the subject of the question (heuristic: "Show me E012's")
D. Other (please describe)

**Recommended:** A — refuse if ANY other employee ID appears. This is simple, enforceable in code, and matches the guardrail: "a question about another employee's claims is refused before any AI call". If someone asks "Me vs E012", that's still asking about another employee.

[Answer]: A

---

## Question 3: LangGraph state structure for the agent
The agent needs to track: conversation history, AI call count, tool results, reply text, and steps.

A. One state dict with all keys: contents, ai_calls, tool_results, reply, steps
B. Separate dicts for read-only data (passed but not modified) vs state
C. Minimal state (just contents and counter); compute others in steps
D. Other (please describe)

**Recommended:** A — one state dict. It's simpler and clearer for a small agent. All fields change during steps (not in edges), and all are needed for the final return.

[Answer]: A

---

## Question 4: Tool error handling in agent.answer()
If a tool call fails (e.g., MCP returns an error), should the agent:

A. Catch the error, include it in tool_results, and send it to the model in the next call
B. Catch the error, log it, and stop (return early with what we have)
C. Let the error bubble up to handler.py's exception handler
D. Other (please describe)

**Recommended:** A — catch the error and pass it to the model. The model is smart enough to handle tool failures, and it matches the architecture: tool_step() already has code to show failed tools in the steps. This keeps the agent running.

[Answer]: A

---

## Question 5: Stopping condition after 4 AI calls
The spec says "the agent stops after 4 AI calls for one message". If the model asks for a tool on the 4th call:

A. Allow the tool call, then end (tool runs, no 5th AI call)
B. Refuse the tool and end immediately (no tool runs)
C. Count the check at the START of the step (before incrementing), so 4th call can still ask for tools
D. Other (please describe)

**Recommended:** C — count at the start. This means calls 1–4 can all ask for tools; the 5th call is refused. It's the most flexible and matches "stops after 4 AI calls": we stop issuing new calls, not in the middle of one.

[Answer]: C

---

## Question 6: Integration with handler.py's trace
handler.py wraps the agent in `@traceable`, which sends the work to LangSmith. Should agent.answer():

A. Use its own traceable decorators for detailed tracing of the graph
B. Return data unchanged; let handler.py's trace wrap it all
C. Log internal steps but not use decorators (avoid nested traces)
D. Other (please describe)

**Recommended:** B — return data unchanged. handler.py already has the trace; adding nested traces inside the agent would clutter LangSmith. The model calls inside the agent are already traced by call_model().

[Answer]: B

