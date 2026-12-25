import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", BASE / "data"))
SOURCE_DB = Path(os.getenv("SOURCE_DB", DATA_DIR / "client_intel.db"))
DB_PATH = Path(os.getenv("DB_PATH", BASE / "db" / "client_intel.db"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", BASE / "outputs"))
PROMPT_DIR = BASE / "prompts"
CONFIG_DIR = BASE / "app"

AS_OF = os.getenv("AS_OF", "2026-11-01")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
