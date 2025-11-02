# agent/tools/ocr_tool.py
import os
from PIL import Image
import pytesseract
import google.generativeai as genai
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
from dotenv import load_dotenv
load_dotenv()

USE_GEMINI = os.getenv("USE_GEMINI", "0") == "1"
API_KEY = os.getenv("GOOGLE_API_KEY")

if USE_GEMINI:
    genai.configure(api_key=API_KEY)

def ocr_local(image_path: str) -> str:
    img = Image.open(image_path)
    text = pytesseract.image_to_string(img)
    return text

def ocr_gemini_vision(image_path: str) -> str:
    # simple wrapper: Gemini Vision can accept image bytes; lang depends on package details
    img = Image.open(image_path)
    model = genai.GenerativeModel("gemini-2.0-flash")
    # Gemini can handle multimodal prompt content; using a simple textual instruction with image
    # NOTE: actual SDK calls may differ; adjust if needed per google-generativeai docs
    result = model.generate_content(["Extract text, date, amount, merchant, currency,purpose in python dictionary format from this receipt:", img])
    print("Gemini vision sucees:",result.text)
    return result.text

def extract_text(image_path: str) -> str:
    if USE_GEMINI and API_KEY:
        try:
            print("Gemini vision call")
            return ocr_gemini_vision(image_path)
        except Exception as e:
            print("Gemini vision failed, falling back to local OCR:", e)
    return ocr_local(image_path)
