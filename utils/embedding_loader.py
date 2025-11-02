# utils/embedding_loader.py
import os
import json
#from langchain_google_genai import GoogleGenerativeAIEmbeddings
import chromadb
#from langchain.docstore.document import Document
from langchain_core.documents import Document
from langchain_community.embeddings import SentenceTransformerEmbeddings
from dotenv import load_dotenv
load_dotenv()

google_api_key = os.getenv("GOOGLE_API_KEY")

if not google_api_key:
    raise ValueError("GOOGLE_API_KEY not found. Please check your .env file.")

def build_chroma():
    base = "data/policy_docs"
    docs = []
    for fname in os.listdir(base):
        if fname.endswith(".txt"):
            with open(os.path.join(base, fname), "r", encoding="utf-8") as f:
                content = f.read()
                docs.append(Document(page_content=content, metadata={"source": fname}))
    if not docs:
        print("No policy docs found.")
        return
    #embed = GoogleGenerativeAIEmbeddings(model="models/embedding-001",google_api_key=google_api_key)
    embed = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    client = chromadb.PersistentClient(path="vectorstore/chroma_db")
    collection = client.get_or_create_collection("expense_policies")
    for i, doc in enumerate(docs):
        emb = embed.embed_query(doc.page_content)
        collection.add(ids=[f"policy_{i}"], documents=[doc.page_content], embeddings=[emb])
    print("Chroma vector store built at vectorstore/chroma_db")

if __name__ == "__main__":
    build_chroma()
