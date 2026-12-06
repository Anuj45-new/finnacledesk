# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a secure tool to the MCP server that returns an employee's own expense claims. The tool enforces data privacy: an employee can only see their own claims, never another employee's data, regardless of how the AI model phrases the request.

## Functional Requirements

**FR1: Tool declaration and naming**  
The tool is named `get_my_expense_claims` and registered with the MCP server using FastMCP's `@mcp.tool()` decorator.

**FR2: Zero-input design**  
The tool accepts no input parameters. An empty Pydantic model (`class GetMyExpenseClaimsInput(BaseModel): pass`) enforces this constraint, making it impossible for the AI model to specify which employee's claims to retrieve.

**FR3: Secure asker identification**  
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is missing, the tool raises `ValueError("No asker_id in request metadata")`.

**FR4: Data filtering and sorting**  
The tool reads `data/expense_claims.csv`, filters for claims where `employee_id` matches the asker, and returns them sorted by `expense_date` descending (newest first), so "my last claim" is the first one returned.

**FR5: JSON output format**  
The tool returns a JSON list of claim objects. Each claim includes all CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as integer), `status`, `decided_by`, `submitted_on`. Dates remain in YYYY-MM-DD format. Empty fields (like `decided_by` for pending claims) are preserved as empty strings.

**FR6: Unknown employee handling**  
If the asker's employee ID doesn't match any claims in the CSV, the tool returns an empty list `[]`.

**FR7: Tool description for AI model**  
The tool's docstring describes what it returns, each field and its format, that amounts are in rupees, that dates are YYYY-MM-DD, and that the tool takes no input.

**FR8: Logging**  
The tool logs to standard error only (using Python's logger), stating `"get_my_expense_claims called by {asker_id}"`. Nothing is printed to standard output, which would break the MCP protocol.

## Guardrails

**G1: Cross-employee data leakage (critical security requirement)**  
The tool MUST NEVER return claims belonging to any employee other than the asker. This is enforced by:
- Reading `asker_id` from the system-controlled `_meta`, never from model-generated arguments
- Filtering the CSV data to match only the asker's `employee_id`
- Having zero input parameters, so the model cannot request another employee's data

**G2: Protocol integrity**  
The tool MUST NEVER write to standard output (using `print()` or similar), as the MCP server uses stdout for protocol messages. All logging goes to stderr via Python's logging module.

**G3: No modification to given files**  
The tool is added only to `finnacle_mcp_server/server.py`. Given files (`mcp_runtime.py`, `tests/test_module3a.py`, CSV data files) remain unchanged.

**G4: Library version stability**  
The `mcp` library stays at version 1.30.0 as pinned in `pyproject.toml`. No dependency changes are made.

## How Requirements Will Be Tested

**T1: Locked test suite**  
`uv run pytest tests/test_module3a.py` must pass all 7 tests:
- Tool exists in MCP server's tool list
- Employee E017 sees only claim EXP-0033
- Employee E012 sees claims EXP-0031 and EXP-0027, newest first
- Each claim has all 8 required fields
- Tool's input schema has no properties (zero inputs)
- Call without asker fails with error mentioning "asker"
- Unknown employee E999 gets empty list

**T2: Manual tool verification**  
`uv run tools_check.py --as E017` returns claim EXP-0033 only.  
`uv run tools_check.py --as E012` returns claims EXP-0031 and EXP-0027 only.

**T3: System integration check**  
`uv run check.py` passes all existing checks (environment, endpoints, Gemini, LangSmith, handler, handbook index).

**T4: Security audit**  
Key check on staged files (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`) finds no API keys.
