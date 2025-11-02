# agent/tools/policy_tool.py
import os, json
from langchain.tools import tool
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import chromadb
import google.generativeai as genai
from utils.prompts import RULE_VALIDATION_PROMPT
from dotenv import load_dotenv
load_dotenv()

USE_GEMINI = os.getenv("USE_GEMINI", "0") == "1"
API_KEY = os.getenv("GOOGLE_API_KEY")
if USE_GEMINI:
    genai.configure(api_key=API_KEY)

@tool("policy_validate", return_direct=True)
def policy_validate(expense_json_str: str) -> str:
    """
    expense_json_str: JSON string of expense extracted fields
    Returns JSON string of validation result
    """
    expense = json.loads(expense_json_str)
    # Chroma retrieval
    client = chromadb.PersistentClient(path="vectorstore/chroma_db")
    coll = client.get_collection("expense_policies")
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    query_text = f"{expense.get('country','')} {expense.get('department','')} {expense.get('purpose','')}"
    query_emb = embeddings.embed_query(query_text)
    res = coll.query(query_embeddings=[query_emb], n_results=2)
    # take top doc
    top_doc = res['documents'][0][0] if res and res.get('documents') else ""
    # use Gemini to validate against the policy
    if USE_GEMINI:
        model = genai.GenerativeModel("gemini-2.0-flash")
        prompt = RULE_VALIDATION_PROMPT.format(expense_json=json.dumps(expense), policy_text=top_doc)
        resp = model.generate_content(prompt)
        return resp.text
    # fallback simple validation
    amount = expense.get("amount", 0) or 0
    date = expense.get("date")
    issues = ""
    # apply global Uber rule example
    import datetime
    try:
        d = datetime.datetime.strptime(date, "%Y-%m-%d") if date else None
    except:
        d = None
    cutoff = datetime.datetime(2024,6,1)
    global_threshold = 50.0 if (d and d < cutoff) else 75.0
    if amount and amount <= global_threshold:
        return json.dumps({"applies": True, "approval_steps": [], "issues": "", "confidence": 0.9, "needs_clarification": False})
    else:
        return json.dumps({"applies": True, "approval_steps": ["Manager Approval"], "issues": "Amount above global threshold", "confidence": 0.85, "needs_clarification": False})
