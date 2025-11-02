CLASSIFICATION_PROMPT = """
You are an expense classification assistant.
Given the receipt text below, extract the following strictly as JSON:
- country: 'US'/'EU'/'APAC' or detected currency
- amount: number (float)
- date: YYYY-MM-DD if present (try to normalize)
- merchant: string
- purpose: one of ["Client meeting","Travel - Local transport","Meal","Software","Other","Unclear"]
- department: one of ["Sales","Engineering","HR","Finance","Other","Unknown"]
- confidence: float between 0 and 1 indicating classification confidence

Receipt text:
{receipt_text}

Return JSON only.
"""

RULE_VALIDATION_PROMPT = """
You are a policy validation assistant.

Given:
Expense details: {expense_json}
Candidate policy text: {policy_text}

Answer strictly in JSON with keys:
- applies: true/false
- approval_steps: list of steps or empty list
- issues: string (if any)
- confidence: float (0-1)
- needs_clarification: true/false

If the policy is ambiguous or missing data, set needs_clarification to true and provide a clarifying question in 'issues'.
"""
