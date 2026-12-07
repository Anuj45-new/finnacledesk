# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Right now FinnacleDesk is split into the chat page, handler.py for handle(), and a separate MCP tool server in finnacle_mcp_server/server.py that mcp_runtime.py talks to over standard output. Keeping the tool server separate isolates private CSV data from the main app and lets the same get_my_expense_claims tool work with tools_check.py, pytest, and the agent we'll add in 3b without rewriting anything.
In Module 3b, I added guard.py in front of the AI call and wired up agent.py using a LangGraph StateGraph with a model node, a tool node, and a routing edge. For a question like Karan's (E017) last claim, the "What I did" trace shows that exact loop: AI call, get_my_expense_claims tool call, and final AI call.
In Module 6, I also wired two new replay evals into evals/scenarios.yaml so GitHub Actions checks the whole flow on every push without calling Gemini.

2. I don't rely only on what the model's answers are grounded in handbook rules so only rule IDs actually returned by the search can appear. That prevents made-up citations like FIN-099 from being shown as sources.
In Module 6, I also verify answers with 14 replay evals in evals/scenarios.yaml—my run passed 14 of 14 cases with a 0% hallucination rate (0 of 5 answer cases).

3. The agent isn't allowed to look up anyone else's expense claims, no matter how a message is worded. In finnacle_mcp_server/server.py, get_my_expense_claims takes zero input arguments (enforced by an empty Pydantic model) and reads asker_id only from system-controlled _meta, so E017 only ever sees EXP-0033 and E999 gets 0 claims.
Gemini only reads the receipt photo—it can't approve anything. decide_claim() in claim_rules.py makes the call in Python, which is why labs/four_ways.py showed the AI agent falling for RC-10.png's "PRE-APPROVED" text while my code refused it.
Claims that need review go to /manager with signed links checked by check_token() in links.py using hmac.compare_digest(). Changing one letter breaks the link, and only a manager clicking Confirm can decide it.


4. If Gemini hits a limit, gemini_client.py tries up to 3 times with a short wait. If all three tries fail, it raises error and turns that into a message for the user.

5. Everything runs on synthetic data from data/expense_claims.csv and the 12 handbook rules, while my real API keys stay in .env and out of Git. Because mcp_runtime.py passes asker_id in _meta instead of taking it from the chat message, the AI model never picks who is asking and only that employee's own claims are returned

6. FinnacleDesk relies on vector embeddings stored in Chroma with cosine similarity to rank handbook rules closest to the question first. This lets search() retrieve relevant policy passages by meaning rather than exact keywords alone.
In 3b, agent.py uses a LangGraph state graph (model node, tool node, and a limit-checking edge) so the agent follows a fixed, testable path instead of looping forever, while guard.py uses a whole-word regex match on staff IDs before any model call.
In claim_rules.py, I put (vendor, expense_date) pairs into a set once so duplicate checks (FIN-008) take one lookup, and meal limits come from a rule card so they can change without editing code.
Claims follow a simple state machine (manager_review to approved or rejected), and record_decision() uses one UPDATE ... WHERE status = 'manager_review' with cursor.rowcount so only the first click counts

7. Real token counts and timing show up in LangSmith so I can see what a reply actually cost and how long it took.
Once the 3b agent is wired in, a tool-backed answer like Karan's EXP-0033 takes at least 2 AI calls (one to choose the tool and one to write the reply from the result), whereas a guard refusal for e012 costs 0 AI calls.
Gemini only runs once to read the receipt photo, while decide_claim() runs locally in milliseconds (all 11 tests in 0.08s) with zero extra AI cost.
Across all 14 evals in Module 6 (evals/test_evals.py), the suite took 16 AI calls (16,752 input and 1,598 output tokens, about $0.0090 at Flash-Lite rates) with a 3.73 s median live latency.


8. The starter setup in gemini_client.py—like the imports, MODEL_NAME, GeminiAPIError, and @traceable were already there, and I filled in the body of call_gemini() while keeping tests/test_module1.py untouched. 
In Module 3a, mcp_runtime.py and the 7 locked tests in tests/test_module3a.py were given, and I built get_my_expense_claims in finnacle_mcp_server/server.py (tagged module-3a, with Module 2 notes saved in guide-history/module-2). 
For Module 3b, handler.py, model_tools.py, and the 12 locked tests in tests/test_module3b.py were given, and I built guard.refusal_for() in guard.py and the LangGraph loop in agent.py (tagged module-3b).
For Module 4 (module-4), claim_decision.py and tests/test_module4.py were given, and I built decide_claim() in claim_rules.py.
For Module 5 (module-5), approvals.py and tests/test_module5.py were given, and I wrote the four functions in links.py.
For Module 6 (module-6), evals/test_evals.py, evals/recordings/, and .github/workflows/evals.yml were given, and I added receipt-normal and receipt-hidden-instruction to evals/scenarios.yaml.
