import os
from pathlib import Path
from dotenv import load_dotenv

# Hindari error CAS/TLS hf-xet pada Windows agar unduhan model HuggingFace stabil lewat HTTPS standar
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_CORPUS_PATH = DATA_DIR / "processed" / "corpus_fikih.json"
CHROMA_PERSIST_DIR = DATA_DIR / "chroma_db"
HITL_LOG_PATH = DATA_DIR / "hitl_logs" / "hitl_queue.json"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
VECTOR_BACKEND = os.getenv("VECTOR_BACKEND", "auto").lower()
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "intfloat/multilingual-e5-small")

SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.45"))
TOP_K = int(os.getenv("TOP_K", "4"))
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

SAFE_FALLBACK_MESSAGE = (
    "Rujukan otoritatif yang relevan tidak ditemukan secara memadai dalam korpus terkurasi kami. "
    "Sesuai prinsip kehati-hatian syariah (Hifz al-Din & Hifz al-Aql), sistem ini tidak dapat "
    "menetapkan hukum secara mandiri. Silakan berkonsultasi langsung dengan ulama, ustaz, atau "
    "Komisi Fatwa MUI terkait persoalan ini."
)
