"""Quick test to verify Gemini API key and embedding model work."""
from dotenv import load_dotenv
import os
load_dotenv()

key = os.getenv("GEMINI_API_KEY")
print(f"Key present: {bool(key)}")
if key:
    print(f"Key prefix: {key[:12]}...")

from langchain_google_genai import GoogleGenerativeAIEmbeddings
try:
    emb = GoogleGenerativeAIEmbeddings(
        model="models/text-embedding-004",
        google_api_key=key
    )
    result = emb.embed_query("test insurance coverage")
    print(f"Embedding OK — dimensions: {len(result)}")
except Exception as e:
    print(f"Embedding FAILED: {e}")
    # Try listing available models
    try:
        import google.generativeai as genai
        genai.configure(api_key=key)
        print("\nAvailable embedding models:")
        for m in genai.list_models():
            if "embed" in m.name.lower():
                print(f"  {m.name}")
    except Exception as e2:
        print(f"Could not list models: {e2}")
