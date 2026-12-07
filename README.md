# FinnacleDesk

An AI-powered employee service desk for FinWorks Finance policy questions and expense claim processing. Built with safety-first architecture: **AI reads, code decides**.

## What It Does

FinnacleDesk helps employees with:
- **Finance policy questions** – searches the handbook and cites rule IDs with confidence scores
- **Expense claim status** – shows an employee's own claims only, never another employee's data
- **Receipt submission** – OCR extracts receipt details, pure Python rules decide approval
- **Manager review workflow** – cryptographically signed approve/reject links with first-click-wins atomicity

The system refuses requests that name other employees before the AI sees them, enforces a 4-call loop limit, and uses deterministic Python logic (not AI) for all claim decisions.

## Core Design: AI Reads, Code Decides

- **Pre-AI guard** (`guard.py`) blocks requests naming other staff IDs using regex before any model call
- **Zero-input MCP tool** (`get_my_expense_claims`) receives `asker_id` in request `_meta`, never from the model
- **Pure Python decision engine** (`claim_rules.py`) applies FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate) with O(1) set lookup
- **Loop limit** (`MAX_AI_CALLS = 4` in `agent.py`) prevents runaway token spending
- **Signed approval links** (`links.py`) use HMAC-SHA256 + `hmac.compare_digest()` with atomic SQL `UPDATE WHERE status = 'manager_review'`

## Tech Stack

- **AI**: Google Gemini 3.5 Flash-Lite via LangGraph agent loop
- **Tools**: Model Context Protocol (MCP) server built with FastMCP
- **Search**: ChromaDB with Gemini embeddings for handbook retrieval
- **Web**: FastAPI + vanilla JavaScript UI
- **Data**: SQLite for claims, CSV for employees/rules
- **Testing**: pytest with record-and-replay evals (no API calls in CI)
- **Observability**: LangSmith tracing

## Local Setup

### Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) package manager

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd FinnacleDesk

# Install dependencies
uv sync

# Build the handbook search index (uses Gemini embeddings)
uv run build_index.py

# Create .env file with API keys (never commit this file)
# GEMINI_API_KEY=your_gemini_api_key_here
# LANGSMITH_API_KEY=your_langsmith_key_here (optional)
```

**Note**: `.env` is gitignored. The keys needed are:
- `GEMINI_API_KEY` – get yours at https://ai.google.dev/gemini-api/docs/api-key
- `LANGSMITH_API_KEY` – optional, for trace observability

### Run the App

```bash
uv run main.py
```

Open http://127.0.0.1:8000 in your browser.

## Testing

### Run All Tests

```bash
uv run pytest
```

### Run Replay Evals (No API Calls)

Evals use pre-recorded Gemini responses, so they run on GitHub Actions without keys and cost nothing:

```bash
MODEL_MODE=replay uv run pytest evals -s
```

**Latest CI Results** (14 cases):
- ✅ **14/14 passed**
- 🎯 **0% hallucination rate** (0 of 5 answer cases invented rules or treated made-up rules as real)
- 💰 **Cost**: Free tier ($0.0090 estimated at Gemini 3.5 Flash-Lite list pricing — 16 AI calls, 16,752 input + 1,598 output tokens, plus 3 embedding calls)
- ⚡ **Median latency**: 3.73s per case (across the 12 cases that call Gemini)

## Project Structure

```
FinnacleDesk/
├── agent.py                 # LangGraph agent loop with MAX_AI_CALLS limit
├── guard.py                 # Pre-AI regex check for other employee IDs
├── handler.py               # Message routing and citation assembly
├── mcp_runtime.py           # MCP session management
├── claim_rules.py           # Pure Python claim decision logic
├── claim_decision.py        # Gathers data for claim_rules.decide_claim()
├── links.py                 # HMAC-SHA256 approval link signing
├── approvals.py             # Manager review workflow
├── finnacle_mcp_server/
│   └── server.py           # MCP tools: search_handbook, get_my_expense_claims
├── evals/
│   ├── scenarios.yaml      # 14 eval cases covering Modules 1-5
│   ├── test_evals.py       # Eval runner
│   └── recordings/         # Pre-recorded Gemini responses for replay
├── data/
│   ├── employees.csv       # Staff list with grades
│   ├── expense_claims.csv  # Seeded claims
│   └── rule_card.csv       # Meal limits and deadlines by grade
├── handbook/               # Finance policy markdown
├── receipts/               # Sample receipt images
└── ui/                     # Chat interface
```

## Security & Reliability

1. **Pre-AI refusal** – `guard.refusal_for()` regex blocks other employee IDs before model sees the message
2. **Metadata-only identity** – `asker_id` travels in `_meta`, the model cannot inject an employee ID
3. **Bounded loops** – `MAX_AI_CALLS = 4` prevents infinite tool-calling cycles
4. **Deterministic decisions** – `claim_rules.decide_claim()` uses pure Python, O(1) duplicate check with set
5. **Tamper-proof links** – HMAC-SHA256 signatures verified with `hmac.compare_digest()`, atomic first-click-wins SQL `UPDATE`

## CI/CD

`.github/workflows/evals.yml` runs on every push:
- Installs dependencies with `uv sync --frozen`
- Builds the handbook index in replay mode (uses recorded embeddings)
- Runs all tests + evals with coverage report
- **No secrets required** – `MODEL_MODE=replay` uses recordings from `evals/recordings/`

## Contributing

This project was built as a learning exercise for safe AI system design. The module structure (Modules 1-6) reflects the course progression. See [ARCHITECTURE.md](ARCHITECTURE.md) for system design details, and `guide-docs/` and `guide-history/` for detailed design decisions and audit trail.

## License

MIT
