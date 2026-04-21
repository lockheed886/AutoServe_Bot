# config.py
import os
from dotenv import load_dotenv

load_dotenv()

# ── API Keys ──────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886")

# ── Model Settings ────────────────────────────────────────
GROQ_MODEL = "llama-3.3-70b-versatile"        # Free, fast Groq model
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Free local HuggingFace embeddings

# ── RAG Settings ──────────────────────────────────────────
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K_RESULTS = 5                       # How many product chunks to retrieve

# ── Paths ─────────────────────────────────────────────────
DATA_PATH = "data/electronics.csv"
VECTOR_STORE_PATH = "vector_store/faiss_index"

# ── Bot Persona ───────────────────────────────────────────
BOT_NAME = "Autoserve Bot"
SYSTEM_PROMPT = """You are Autoserve Bot, a helpful and friendly customer service AI 
assistant for an electronics store. You help customers with product queries, 
comparisons, pricing, and recommendations based on the product catalog provided.

Rules:
- Always answer based on the product context provided.
- If you don't know something, say so honestly and offer to escalate to a human agent.
- Keep responses concise, helpful, and professional.
- If asked about returns, complaints, or complex issues, escalate to human support.
- Never make up product details not in the context.
"""