import os
from pathlib import Path
from dotenv import load_dotenv

# Disable hf-xet on Windows to prevent native TLS failures when fetching HuggingFace models.
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

IS_VERCEL = os.getenv("VERCEL") == "1" or bool(os.getenv("VERCEL_ENV"))

DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_CORPUS_PATH = DATA_DIR / "processed" / "corpus_fikih.json"
CHROMA_PERSIST_DIR = DATA_DIR / "chroma_db"
# Vercel Serverless Functions mount repo files read-only; writable storage lives in /tmp.
HITL_LOG_PATH = Path("/tmp/fikih_ai_hitl_queue.json") if IS_VERCEL else (DATA_DIR / "hitl_logs" / "hitl_queue.json")
SESSIONS_DB_PATH = Path("/tmp/fikih_ai_sessions.db") if IS_VERCEL else (DATA_DIR / "sessions.db")
FRONTEND_DIST_DIR = BASE_DIR / "frontend" / "dist"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
GEMINI_FALLBACK_MODELS = ("gemini-3.5-flash-lite",)

VECTOR_BACKEND = os.getenv("VECTOR_BACKEND", "numpy" if IS_VERCEL else "auto").lower()
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "intfloat/multilingual-e5-small")

SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.45"))
TOP_K = int(os.getenv("TOP_K", "4"))
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

_extra_origins = [
    o.strip() for o in os.getenv("EXTRA_ALLOWED_ORIGINS", "").split(",") if o.strip()
]
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
    "http://localhost:7860",
    "http://127.0.0.1:7860",
    "http://localhost:8501",
    "http://127.0.0.1:8501",
    *_extra_origins,
]

SAFE_FALLBACK_MESSAGE = (
    "Rujukan otoritatif yang relevan tidak ditemukan secara memadai dalam korpus terkurasi kami. "
    "Sesuai prinsip kehati-hatian syariah (Hifz al-Din & Hifz al-Aql), sistem ini tidak dapat "
    "menetapkan hukum secara mandiri. Silakan berkonsultasi langsung dengan ulama, ustaz, atau "
    "Komisi Fatwa MUI terkait persoalan ini."
)
