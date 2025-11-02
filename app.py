# app.py
import streamlit as st
import os, json, sqlite3, uuid
from dotenv import load_dotenv
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from agent.expense_agent import get_agent
from agent.tools.ocr_tool import extract_text
from utils.embedding_loader import build_chroma  # ensure vector store exists

# prepare DB for audit logs
DB_PATH = "logs/audit.sqlite"
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS audits (
    id TEXT PRIMARY KEY,
    timestamp TEXT,
    filename TEXT,
    merged JSON,
    validation JSON,
    classification JSON,
    decision JSON
)
""")
conn.commit()

st.title("Expense Reimbursement Agent — Upload Receipt")

# ensure vectorstore exists (attempt to build if missing)
if not os.path.exists("vectorstore/chroma_db"):
    st.info("Building policy vector store (first run) — this may take a moment.")
    build_chroma()

# init LLM
USE_GEMINI = os.getenv("USE_GEMINI", "0") == "1"
API_KEY = os.getenv("GOOGLE_API_KEY")
if USE_GEMINI and API_KEY:
    llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0)
else:
    # fallback: use a lightweight local mock via langchain LLM? For simplicity we will still create ChatGoogle but it will error if API absent
    llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0)

agent = get_agent(llm)

uploaded_file = st.file_uploader("Upload receipt (jpg/png/pdf)", type=["jpg","png","jpeg","pdf"])
if uploaded_file:
    save_path = os.path.join("uploads", uploaded_file.name)
    os.makedirs("uploads", exist_ok=True)
    with open(save_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    st.image(save_path, caption="Uploaded receipt")
    if st.button("Analyze Receipt"):
        st.info("Running OCR & agent pipeline...")
        # Step 1: OCR
        ocr_text = extract_text(save_path)
        st.subheader("OCR Text")
        st.text(ocr_text[:300] + ("..." if len(ocr_text) > 300 else ""))

        # Step 2: Agent-driven classification and validation
        # We'll call tools via agent.run instructions (agent will pick tools)
        # First instruct agent to classify
        classify_prompt = f"Use ClassifyReceipt tool to parse the following receipt text and return JSON:\n\n{ocr_text}"
        print("BEFORE classify prompt:",classify_prompt)
        classification = agent.invoke(classify_prompt)
        print("AFTER INVOKE CLASSIFY PROMPT")
        st.subheader("Classification (LLM output)")
        st.json(json.loads(classification))

        # Next use policy retrieval + validation tool
        # pass classification JSON to policy tool
        validation = agent.invoke(f"Use PolicyValidate tool with this expense JSON:\n{classification}")
        st.subheader("Validation (Policy tool output)")
        st.json(json.loads(validation))

        # Approval decision (combine validation + classification)
        combined_input = f"{validation}|||{classification}"
        decision = agent.invoke(f"Use ApprovalDecision tool with combined payload:\n{combined_input}")
        st.subheader("Decision")
        try:
            decision_json = json.loads(decision)
        except:
            decision_json = {"raw": decision}
        st.json(decision_json)

        # HITL if needed: if decision indicates pending_human we render explicit UI for human
        if decision_json.get("hitl_needed") or decision_json.get("final_status") == "pending_human":
            st.warning("Human-in-the-loop required. Please answer the clarifying question below.")
            # ask question and let human fill form
            user_purpose = st.selectbox("Purpose", ["Client meeting", "Travel - Local transport", "Meal", "Software", "Other"])
            user_dept = st.selectbox("Department", ["Sales", "Engineering", "HR", "Finance", "Other"])
            corrected_amount = st.text_input("Correct Amount (if OCR wrong)", value=str(json.loads(classification).get("amount", "")))
            if st.button("Submit Human Review"):
                # create a corrected classification
                corrected = json.loads(classification)
                try:
                    corrected["amount"] = float(corrected_amount)
                except:
                    corrected["amount"] = corrected.get("amount")
                corrected["purpose"] = user_purpose
                corrected["department"] = user_dept
                corrected["confidence"] = 0.99
                # re-run validation
                new_validation = agent.invoke(f"Use PolicyValidate tool with this expense JSON:\n{json.dumps(corrected)}")
                st.subheader("Re-validation after human review")
                st.json(json.loads(new_validation))
                # re-decide
                new_combined = f"{new_validation}|||{json.dumps(corrected)}"
                new_decision = agent.invoke(f"Use ApprovalDecision tool with combined payload:\n{new_combined}")
                st.subheader("Final Decision after HITL")
                st.json(json.loads(new_decision))
                # persist audit
                uid = str(uuid.uuid4())
                cur.execute("INSERT INTO audits (id,timestamp,filename,merged,validation,classification,decision) VALUES (?,?,?,?,?,?,?)",
                            (uid, __import__('datetime').datetime.utcnow().isoformat(), uploaded_file.name, json.dumps(corrected), new_validation, json.dumps(corrected), new_decision))
                conn.commit()
                st.success("Audit logged and final decision stored.")
        else:
            # no HITL, persist audit as-is
            uid = str(uuid.uuid4())
            cur.execute("INSERT INTO audits (id,timestamp,filename,merged,validation,classification,decision) VALUES (?,?,?,?,?,?,?)",
                        (uid, __import__('datetime').datetime.utcnow().isoformat(), uploaded_file.name, classification, validation, classification, decision))
            conn.commit()
            st.success("Auto-decision stored in audit log.")
