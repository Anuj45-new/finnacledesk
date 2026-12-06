# Execution Plan - Module 3a

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py`
**Change type:** Add new tool function

**What will be added:**
- Empty Pydantic input model: `GetMyExpenseClaimsInput(BaseModel)` with no fields
- Tool function `get_my_expense_claims()` decorated with `@mcp.tool()`
- Tool docstring describing return format for the AI model
- Logic to read asker from `ctx.request_context.meta.asker_id`
- ValueError raised if asker_id is None
- CSV reading of `data/expense_claims.csv`
- Filtering by employee_id matching asker
- Sorting by expense_date descending
- JSON serialization and return

**Location in file:** After the existing `search_handbook` tool, below the comment "# Module 3a: add the get_my_expense_claims tool below this line."

## Tests to Write

No new test files needed. The locked test suite `tests/test_module3a.py` already covers all requirements.

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - Verify all 7 tests pass
2. `uv run tools_check.py --as E017` - Verify E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` - Verify E012 sees EXP-0031 and EXP-0027
4. `uv run check.py` - Verify system integration remains healthy

## What Will NOT Be Done

- No changes to `mcp_runtime.py` (already handles _meta correctly)
- No changes to `handler.py` (Module 3b will add the agent that calls this tool)
- No changes to CSV data files (they are given test data)
- No changes to `tests/test_module3a.py` (locked test file)
- No new dependencies (using csv from stdlib, json and logging already imported)
- No pagination or filtering beyond employee_id (all claims fit in one response)
- No data validation of claim values (amounts, statuses, dates are returned as-is)

## Work Units

This module contains **one unit of work**: add the `get_my_expense_claims` tool to the MCP server.
