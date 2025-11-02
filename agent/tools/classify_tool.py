# agent/tools/classify_tool.py
import os, json
from langchain.tools import tool
from utils.prompts import CLASSIFICATION_PROMPT
import google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()

USE_GEMINI = os.getenv("USE_GEMINI", "0") == "1"
API_KEY = os.getenv("GOOGLE_API_KEY")
if USE_GEMINI:
    genai.configure(api_key=API_KEY)

@tool("classify_receipt", return_direct=True)
def classify_receipt(receipt_text: str) -> str:
    """
    Use Gemini (if available) to parse receipt text into structured JSON.
    Returns a JSON string.
    """
    if USE_GEMINI and API_KEY:
        model = genai.GenerativeModel("gemini-2.0-flash")
        prompt = CLASSIFICATION_PROMPT.format(receipt_text=receipt_text)
        resp = model.generate_content(prompt)
        return resp.text
    # fallback simple parser: minimal heuristic JSON
    # extract currency/amount/date via regex
    import re
    m_amt = re.search(r"([$€£]\s*[0-9,]+\.\d{2})", receipt_text)
    amount = None
    currency = None
    if m_amt:
        s = m_amt.group(1)
        currency = s[0]
        amount = float(s.replace(currency,"").replace(",","").strip())
    m_date = re.search(r"(\d{4}-\d{2}-\d{2})", receipt_text)
    date = m_date.group(1) if m_date else None
    # purpose heuristic
    purpose = "Travel - Local transport" if "uber" in receipt_text.lower() or "lyft" in receipt_text.lower() else "Unclear"
    department = "Sales" if "client" in receipt_text.lower() else "Unknown"
    confidence = 0.6
    return json.dumps({
        "country": "US" if "$" in receipt_text else "EU" if "€" in receipt_text else "APAC",
        "amount": amount,
        "date": date,
        "merchant": None,
        "purpose": purpose,
        "department": department,
        "confidence": confidence
    })
