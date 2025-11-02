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
        print("inside classify tool ::::::")
        dict_data={}
        model = genai.GenerativeModel("gemini-2.0-flash")
        prompt = CLASSIFICATION_PROMPT.format(receipt_text=receipt_text)
        print("inside classify tool before model execution prompt:",prompt)
        resp = model.generate_content(prompt)
        print("inside classify tool after model execution")
        try:
            data = json.loads(resp.text)
            dict_data["classification"]=data
        except json.JSONDecodeError:
            # fallback: wrap in dict if Gemini returns plain text
            dict_data["classification"]=resp.text
            #data = {"raw_output": resp.text}
        print("inside classify tool:",resp.txt)
        return dict_data
   