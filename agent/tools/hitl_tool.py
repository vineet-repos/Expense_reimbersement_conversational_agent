# agent/tools/hitl_tool.py
from langchain.tools import tool

@tool("hitl_prompt", return_direct=True)
def hitl_prompt(question: str) -> str:
    """
    This tool is intended to be used by the agent to ask the front-end to ask a human.
    In Streamlit we intercept such tool calls and render UI for human to answer.
    For CLI fallback, we simply input().
    """
    try:
        # in local CLI mode, ask via input
        return input(f"HITL: {question}\nYour answer: ")
    except Exception:
        return "HUMAN_ANSWER_PLACEHOLDER"
