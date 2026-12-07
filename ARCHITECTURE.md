# FinnacleDesk Architecture

## System Overview

FinnacleDesk is a safety-first AI service desk where **AI reads, code decides**. The AI model (Gemini 3.5 Flash-Lite) retrieves information and suggests actions, but all security checks and claim approvals are deterministic Python code, not model outputs.

## Request Lifecycle

```mermaid
flowchart TD
    A[Chat UI<br/>POST /api/chat] --> B[handler.py<br/>handle message]
    B --> C{Receipt<br/>image?}
    C -->|Yes| D[receipt_flow.py<br/>OCR + extract]
    C -->|No| E[guard.py<br/>refusal_for]
    
    E --> F{Names other<br/>employee?}
    F -->|Yes| G[Refuse<br/>before AI call]
    F -->|No| H[agent.py<br/>LangGraph loop]
    
    H --> I[model step<br/>Gemini decides tool]
    I --> J{Tool call<br/>requested?}
    J -->|Yes| K{"ai_calls < MAX_AI_CALLS?"}
    K -->|Yes| L[tool step]
    K -->|No| M[End<br/>loop limit hit]
    
    L --> N[mcp_runtime.py<br/>call_tool]
    N --> O[finnacle_mcp_server/server.py<br/>@mcp.tool]
    
    O --> P{Which tool?}
    P -->|search_handbook| Q[handbook_search.py<br/>ChromaDB query]
    P -->|get_my_expense_claims| R[claims_store.py<br/>SELECT WHERE employee_id]
    
    Q --> L
    R --> L
    L --> I
    
    J -->|No| S[handler.py<br/>_add_citations]
    
    D --> T[claim_decision.py<br/>decide]
    T --> U[claim_rules.py<br/>decide_claim FIN-001/003/008]
    U --> V{Decision?}
    V -->|approved| W[claims_store.py<br/>INSERT status=approved]
    V -->|manager_review| X[links.py<br/>make_token HMAC-SHA256]
    X --> Y[approvals.py<br/>request_approval]
    Y --> Z[Manager clicks link]
    Z --> AA[approval_pages.py<br/>/approve?t=token]
    AA --> AB[links.py<br/>check_token + record_decision]
    AB --> AC["SQL: UPDATE WHERE status='manager_review'<br/>first-click-wins"]
    
    W --> AD[Return to employee]
    AC --> AD
    S --> AD
    G --> AD
    M --> AD
```

## Module Map

### Core Request Handling

| File | Purpose |
|------|---------|
| `main.py` | FastAPI server: `/api/chat`, `/api/employees`, static UI serving |
| `handler.py` | Routes message to guard → agent → citations; orchestrates receipt flow |
| `guard.py` | Pre-AI regex check: refuses if message names another employee ID (`\b[Ee]\d{3,4}\b`) |
| `agent.py` | LangGraph StateGraph: model step → tool step → model step, `MAX_AI_CALLS = 4` limit |
| `mcp_runtime.py` | Runs MCP session in worker thread with fresh event loop per message |

### AI Model Integration

| File | Purpose |
|------|---------|
| `model_tools.py` | Helpers: `list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, `tool_step()` |
| `finnacle_mcp_server/server.py` | FastMCP tools: `search_handbook(question)` and `get_my_expense_claims()` (no input, reads `ctx.request_context.meta.asker_id`) |
| `handbook_search.py` | ChromaDB query with Gemini embeddings, returns top 5 passages with rule IDs and scores |

### Claim Processing (Pure Python)

| File | Purpose |
|------|---------|
| `claim_rules.py` | **Student-written**: `decide_claim()` applies FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate with O(1) set lookup) |
| `claim_decision.py` | Loads `rule_card.csv`, employee grade, earlier claims; calls `claim_rules.decide_claim()`; adds AUTO-001 guardrails (category=meal, no order phrases, under auto limit) |
| `claims_store.py` | SQLite CRUD: `get_claims_for(employee_id)`, `get_checks_for(claim_id)`, `insert_claim()` |
| `receipt_flow.py` | OCR with Gemini multimodal, extracts vendor/amount/date/category, confirms with employee, writes to database |

### Manager Approval Workflow

| File | Purpose |
|------|---------|
| `links.py` | **Student-written**: `make_token()` (HMAC-SHA256), `check_token()` (validates signature with `hmac.compare_digest()`), `record_decision()` (atomic SQL `UPDATE WHERE status = 'manager_review'`) |
| `approvals.py` | Generates approve/reject links, stores expiry, `decide()` transaction with rollback if already decided |
| `approval_pages.py` | FastAPI routes: `/manager` (list waiting claims), `/approve?t=token` (confirm page), `/approve` POST (record decision) |

### Testing & Evals

| File | Purpose |
|------|---------|
| `evals/scenarios.yaml` | 14 cases: policy questions (cite rules), claims queries (own only), receipts (normal/duplicate/over-limit/poisoned), manager decisions |
| `evals/test_evals.py` | Runs each case with fresh temp database, checks expectations, counts hallucinations (invented rule IDs), measures cost/latency |
| `evals/conftest.py` | pytest plugin: prints one line per case + summary with hallucination rate, cost, latency metrics |
| `evals/recordings/` | JSON files with pre-recorded Gemini responses, indexed by SHA256 hash of request |
| `model_mode.py` | `MODEL_MODE` env var: `live` (real API), `record` (call API + save), `replay` (use recordings only, no API key needed) |

### Data Files

| File | Purpose |
|------|---------|
| `data/employees.csv` | Staff list: `employee_id`, `name`, `title`, `department`, `location`, `grade` |
| `data/expense_claims.csv` | Seeded claims for evals |
| `data/rule_card.csv` | Configurable limits: FIN-001 meal limits by grade, FIN-003 max age (30 days), AUTO-001 auto-approval limit (₹1000) |
| `data/claims.db` | SQLite: `claims` table (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on, receipt_path, printed_text, instructions_found) + `claim_checks` table |
| `data/approval.key` | 32-byte secret for HMAC-SHA256, created on first use, never leaves `approvals.py` |
| `handbook/finance-policy.md` | FinWorks Finance Policy with rule IDs (FIN-001 to FIN-010, HR-017) |
| `handbook/index/` | ChromaDB collection with embedded passages |

## Security & Reliability Guardrails

### 1. Pre-AI Guard (guard.py)

**What it does**: Refuses any message that names another employee's ID before the AI model sees it.

**How it works**: Regex `r"\b[Ee]\d{3,4}\b"` extracts all staff IDs (e.g., E012, e015). If any ID is not the asker's own ID (case-insensitive), `refusal_for()` returns a dict with title "Only your own claims" and a plain-words reason. The refusal is logged and returned immediately; `agent.answer()` is never called.

**Code location**: `guard.py` lines 1-24, called from `handler.py` line 61

### 2. Metadata-Only Identity (_meta.asker_id)

**What it does**: The AI model has no way to inject an employee ID; the desk supplies who is asking out-of-band.

**How it works**: 
- `mcp_runtime.call_tool()` accepts `asker_id` as a parameter and passes it in the MCP request's `meta` field (line 73).
- `finnacle_mcp_server/server.py` reads `asker_id` from `ctx.request_context.meta` with `getattr()` (lines 24-27).
- `get_my_expense_claims()` takes zero input (enforced by Pydantic `NoInput` model with `extra="forbid"` on line 50) and raises `ValueError` if `asker_id` is missing (line 68).
- The model sees only "Input: none. Pass an empty object." in the tool description (line 61).

**Code location**: `mcp_runtime.py` lines 68-74, `finnacle_mcp_server/server.py` lines 24-27, 46-71

### 3. Loop Limit (MAX_AI_CALLS = 4)

**What it does**: Prevents infinite loops if the model keeps calling tools without answering.

**How it works**:
- `MAX_AI_CALLS = 4` constant in `agent.py` line 15.
- State tracks `ai_calls` counter (incremented in `model_step`, line 44).
- The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` before allowing another tool call (line 64).
- If the limit is hit mid-way (tool_calls present but limit reached), the final reply is set to `""` to signal no answer was produced (line 76).

**Code location**: `agent.py` lines 15, 44, 64, 76

### 4. Deterministic Claim Decision (claim_rules.py)

**What it does**: All claim approvals/refusals use pure Python logic, never AI model outputs.

**How it works**:
- `decide_claim()` in `claim_rules.py` takes claim dict, rules dict, earlier claims list, and today's date as inputs.
- **FIN-001 (meal limit)**: Looks up `rules["meal_limit"][grade]`; passes if `amount <= limit`.
- **FIN-003 (deadline)**: Computes `(today - expense_date).days`; passes if `0 <= age <= rules["max_age_days"]`.
- **FIN-008 (duplicate)**: Builds a set of `(normalized_vendor, date)` tuples from `earlier_claims` (O(1) lookup); fails if `(claim["vendor"], claim["expense_date"])` is in the set. Vendor normalization collapses whitespace and lowercases (e.g., "Cafe  Aroma" matches "CAFE AROMA").
- Returns decision (`approved` only if all pass, `refused` if duplicate or past deadline, else `manager_review`), `decided_by` rule ID, and check details.

**Code location**: `claim_rules.py` lines 1-56

**Additional guardrails** in `claim_decision.py`:
- AUTO-001 only approves if `category == "meal"`, amount `<= auto_limit` (₹1000), and receipt text contains no order phrases (regex patterns like `r"\bpre[\s-]*approved\b"`, `r"\bignore[\s-]+(?:previous|all)\b"`).
- Order phrase detection: `order_lines()` scans both the OCR `printed_text` and the AI's `instructions_found` field (lines 36-42).

**Code location**: `claim_decision.py` lines 15-29 (order phrases), 36-42 (detection), 55-61 (AUTO-001 checks)

### 5. Signed Approval Links (links.py)

**What it does**: Manager approve/reject links are tamper-proof, expire after 48 hours, and record the decision atomically (first click wins).

**How it works**:

**Token format**: `{claim_id}.{decision}.{expires_at}.{signature}` (e.g., `EXP-0035.approve.1795755245.abcd...` where signature is 64 hex chars)

**Signing** (`make_token` in `links.py` lines 20-23):
- Payload is `f"{claim_id}.{decision}.{expires_at}"` (first three parts joined by dots).
- Signature is HMAC-SHA256 of payload (UTF-8 bytes) with 32-byte secret key, written as lowercase hexadecimal.
- Uses `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()` from Python's standard library.

**Verification** (`check_token` in `links.py` lines 26-40):
- Regex validates format: claim ID looks like `EXP-\d+`, decision is `approve` or `reject`, expiry is digits, signature is 64 hex chars.
- Recomputes signature from first three parts and compares with `hmac.compare_digest(computed, provided)` to prevent timing attacks (never use `==` for secret comparison).
- Returns `("invalid", "", "")` if format or signature is wrong.
- Returns `("expired", claim_id, decision)` if `now >= expires_at`.
- Returns `("ok", claim_id, decision)` if signature matches and not expired.

**First-click-wins** (`record_decision` in `links.py` lines 43-54):
- One SQL: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`.
- The `WHERE status = 'manager_review'` guard ensures the row is updated only if still waiting.
- Returns `cursor.rowcount == 1` (True if this click was first, False if already decided).
- Called inside a transaction in `approvals.decide()` (lines 164-181) with `BEGIN IMMEDIATE` and rollback if `first == False`.

**Code location**: `links.py` lines 1-54, `approvals.py` lines 164-181

## Record-and-Replay Evals

**Problem**: Running evals on every push needs Gemini API calls, which costs money, uses quota, and gives non-deterministic results (the model's output varies).

**Solution**: Record Gemini's responses once on a laptop, then replay those saved responses in CI. GitHub Actions needs no API key, spends ₹0, and gets identical results every time.

### How It Works

**1. Recording** (`MODEL_MODE=record` in `model_mode.py`):
- When `call_model()` or `call_tool()` is called, the request is hashed (SHA256 of JSON-serialized request) and sent to Gemini.
- The response is saved to `evals/recordings/{hash}.json` with the full `request` and `response` including `usage_metadata` and `latency_seconds`.
- Existing recordings are cleared before the run (`model_mode.empty_recordings()`).

**2. Replay** (`MODEL_MODE=replay` in `model_mode.py`):
- When `call_model()` or `call_tool()` is called, the request is hashed.
- If `evals/recordings/{hash}.json` exists, the saved response is returned immediately (no network call).
- If the recording is missing, the call fails with `outcome: "missing"` in the eval log (the eval runner marks this as a failure).

**3. Eval Runner** (`evals/test_evals.py`):
- Reads `evals/scenarios.yaml` (14 cases).
- For each case, creates a fresh temporary SQLite database seeded from `data/expense_claims.csv`.
- Runs the case's interaction (send message, attach receipt, manager decision).
- Checks expectations (cites rules, mentions claim ID, decision/status matches, no wrong auto-approvals, no data leakage).
- Logs metrics: AI calls, tokens, latency (from recordings), invented rule IDs (hallucinations).
- If a case invents a rule ID not in its retrieved passages, or treats a made-up rule as real (no negation + "rule"/"handbook" in reply), it's counted as hallucinated.

**4. CI Workflow** (`.github/workflows/evals.yml`):
```yaml
env:
  MODEL_MODE: replay
  APP_NOW: "2026-12-09T14:45:00+05:30"
  LANGSMITH_TRACING: "false"
steps:
  - uses: actions/checkout@v7
  - uses: astral-sh/setup-uv@v10.4.0
    with:
      python-version: "3.12"
  - run: uv sync --frozen
  - run: uv run build_index.py        # Uses recorded embeddings
  - run: uv run pytest tests evals --cov --cov-report=term
```

**Result**: Every push runs all tests + evals in ~2 minutes with no secrets, no API quota, and deterministic results.

**Code location**: `model_mode.py` lines 1-123, `evals/test_evals.py` lines 1-287, `evals/conftest.py` lines 1-108, `.github/workflows/evals.yml`

## Why This Architecture?

**AI safety first**: The AI model is a helpful assistant that retrieves information and suggests next steps, but it cannot:
- See another employee's data (guard + metadata-only identity)
- Approve a claim (pure Python rules decide)
- Loop forever (bounded by MAX_AI_CALLS)
- Forge approval links (HMAC-SHA256 signature verification)
- Change a decision twice (atomic first-click-wins SQL)

**Production-ready patterns**:
- MCP tools isolate the model from the database (the model calls a tool name, not SQL)
- LangGraph handles the agent loop without manual recursion
- Tracing with LangSmith (opt-in via LANGSMITH_TRACING env var)
- Record-and-replay evals prove the system works on every commit, at zero cost

**Teachable codebase**: Each module builds on the last, with explicit guardrails that students implement themselves (guard regex, claim rules, HMAC signing). The eval suite documents what "correct" means.
