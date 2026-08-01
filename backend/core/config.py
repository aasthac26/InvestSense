import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
MARKET_DATA_API_KEY = os.environ.get("MARKET_DATA_API_KEY")
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/stockdash")
LLM_MODEL = os.environ.get("LLM_MODEL", "llama-3.3-70b-versatile")


def validate_config():
    missing = []
    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")
    if not MARKET_DATA_API_KEY:
        missing.append("MARKET_DATA_API_KEY")
    if missing:
        raise RuntimeError(f"Missing required environment variables: {missing}")