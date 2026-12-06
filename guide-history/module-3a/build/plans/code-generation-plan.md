# Code Generation Plan - Module 3a

## Steps

### 1. Add empty Pydantic input model
- [x] Create `GetMyExpenseClaimsInput` class inheriting from `BaseModel`
- [x] Leave the class body empty (using `pass`) to enforce zero inputs
- [x] Place it after the existing `SearchHandbookInput` model

### 2. Create the tool function signature
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Add the `@mcp.tool()` decorator above it
- [x] Place it after the `search_handbook` function, below the Module 3a comment

### 3. Write the tool's docstring
- [x] Describe what the tool returns: JSON list of the employee's expense claims
- [x] List all 8 fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- [x] State that dates are YYYY-MM-DD format
- [x] State that amounts are integers in rupees
- [x] State that it returns newest expense first (by expense_date)
- [x] State explicitly that it takes no input

### 4. Read and validate the asker
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` to read who is asking
- [x] Raise `ValueError("No asker_id in request metadata")` if asker_id is None
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

### 5. Read and parse the CSV
- [x] Import `csv` module at the top of the file
- [x] Open `data/expense_claims.csv` with UTF-8 encoding
- [x] Use `csv.DictReader` to parse rows as dictionaries
- [x] Read all rows into a list

### 6. Filter and sort claims
- [x] Filter the list to include only claims where `row["employee_id"] == asker_id`
- [x] Convert `amount` field from string to integer for each claim
- [x] Sort the filtered claims by `expense_date` descending (newest first)

### 7. Return JSON result
- [x] Use `json.dumps()` to serialize the sorted claims list
- [x] Set `ensure_ascii=False` to preserve any unicode characters
- [x] Return the JSON string

## Implementation Notes

**Why no Annotated input parameter:**  
Unlike `search_handbook`, this tool has zero inputs, so the function signature only has `ctx: Context`.

**Why ValueError not RuntimeError:**  
A missing asker_id is a data validation issue (bad request metadata), not a runtime execution failure.

**CSV path resolution:**  
The path `data/expense_claims.csv` is relative to the project root. The MCP server's `cwd` is set to the project folder by `mcp_runtime.py`, so this relative path works.

**Date sorting:**  
Python's string comparison naturally sorts YYYY-MM-DD dates correctly (lexicographic order matches chronological order), so we can sort the string values directly with `reverse=True` for descending order.
