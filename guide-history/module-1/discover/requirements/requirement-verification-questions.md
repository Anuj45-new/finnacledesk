# Requirements Verification Questions - Module 1

Before writing the requirements, I need to clarify a few technical details:

## Question 1: Response Text Handling
When Gemini returns a response, should we handle cases where the response has no text (empty or None)?

**A.** Return an empty string "" when no text is available  
**B.** Raise GeminiAPIError when no text is available  
**C.** Retry the call if no text is available (counts toward the 3 attempts)  
**D.** Other (please describe)

**Recommended:** A - The docstring says `reply: the answer's text ("" if there is none)`, so return empty string.

[Answer]: A - Return an empty string "" when no text is available

---

## Question 2: Retry Logic Scope
Which exceptions should trigger a retry?

**A.** Only network errors and 5xx server errors  
**B.** Any exception from the generate_content call  
**C.** Only specific Gemini API exceptions (ResourceExhausted, ServiceUnavailable)  
**D.** Other (please describe)

**Recommended:** B - The tests show RuntimeError("503 The model is overloaded") being retried, suggesting any exception should retry.

[Answer]: B - Any exception from the generate_content call

---

## Question 3: Duration Measurement
What should the duration field measure?

**A.** Only the successful API call time  
**B.** Total time including all retries and waits  
**C.** Only the time Gemini takes to respond (excluding network)  
**D.** Other (please describe)

**Recommended:** B - The function represents one logical call to Gemini, so include all retry attempts and waits.

[Answer]: B - Total time including all retries and waits

---

## Question 4: GeminiAPIError Message
What message should GeminiAPIError contain after 3 failed attempts?

**A.** The original exception message from the last attempt  
**B.** A generic message like "Failed to reach Gemini after 3 attempts"  
**C.** A detailed message with all 3 failure reasons  
**D.** Other (please describe)

**Recommended:** B - The rule says "raise GeminiAPIError with a short message", and handler.py shows a friendly message to users.

[Answer]: B - A generic message like "Failed to reach Gemini after 3 attempts"

---

## Assumptions

Based on the code I've read, I'm making these assumptions:

1. **API Key Format**: The GEMINI_API_KEY in .env is already valid and in the correct format for genai.Client
2. **Response Structure**: Gemini's response will always have a usage_metadata attribute with the three token count fields
3. **Thread Safety**: This function doesn't need to be thread-safe (called sequentially per message)
4. **Logging**: The existing logger configuration in gemini_client.py is sufficient; we don't need additional log statements inside call_gemini()
5. **Tenacity Decorator**: We'll use the @retry decorator from tenacity on a helper function, since the outer call_gemini() already has @traceable

Are these assumptions correct?

[Answer]: Yes
