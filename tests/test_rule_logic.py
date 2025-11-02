# tests/test_rule_logic.py
from agent.tools.policy_tool import policy_validate
import json

def test_policy_fallback():
    # expense below old threshold -> auto approval
    expense = {"country":"US", "department":"Sales", "purpose":"Travel - Local transport", "amount":40, "date":"2024-05-01"}
    out = policy_validate(json.dumps(expense))
    res = json.loads(out)
    assert res.get("applies", True) == True
