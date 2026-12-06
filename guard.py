"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern: letter E or e, followed by exactly 3 digits, as a whole word
STAFF_ID_PATTERN = r'\b[Ee]\d{3}\b'


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Normalize asker's ID to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Find all staff IDs in the text
    found_ids = re.findall(STAFF_ID_PATTERN, text)
    
    # Check if any ID is NOT the asker's own ID
    for staff_id in found_ids:
        if staff_id.upper() != asker_id_upper:
            # Another employee's ID was found; refuse
            return {
                "title": "Cannot access another employee's data",
                "reason": "I can only help with your own expense claims and FinWorks policies. "
                          "To ask about another employee's claims, contact the Finance team."
            }
    
    # No other employee ID found; message may proceed
    return None
