# agent/tools/approval_tool.py
from langchain.tools import tool
import json

@tool("approval_decision", return_direct=True)
def approval_decision(validation_json: str, classification_json: str) -> str:
    """
    Combines validation and classification to decide final step.
    Returns JSON string with decision and hitl flag.
    """
    v = json.loads(validation_json)
    c = json.loads(classification_json)
    decision = {"hitl_needed": False, "final_status": "unknown", "reason": None, "approval_steps": []}
    # If model suggests needs_clarification or low confidence -> HITL
    if v.get("needs_clarification") or c.get("confidence", 0) < 0.75:
        decision["hitl_needed"] = True
        decision["final_status"] = "pending_human"
        decision["reason"] = "Low confidence or ambiguous policy"
    else:
        if v.get("approval_steps"):
            decision["final_status"] = "requires_approval"
            decision["approval_steps"] = v.get("approval_steps")
        else:
            decision["final_status"] = "auto_approve"
    return json.dumps(decision)
