import os
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ENV_FILE = BASE / ".env"


def _load_env(path):
    """Minimal .env reader (no dependency): handles BOM, quotes, spaces and 'export ' prefixes."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.replace("export ", "", 1).split("=", 1)
        v = v.strip().strip('"').strip("'")
        if k.strip() and v:
            os.environ[k.strip()] = v


_load_env(ENV_FILE)
DATA_DIR = Path(os.getenv("DATA_DIR", BASE / "data"))
SOURCE_DB = Path(os.getenv("SOURCE_DB", DATA_DIR / "client_intel.db"))
DB_PATH = Path(os.getenv("DB_PATH", BASE / "db" / "client_intel.db"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", BASE / "outputs"))
PROMPT_DIR = BASE / "prompts"
CONFIG_DIR = BASE / "app"

AS_OF = os.getenv("AS_OF", "2026-11-01")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
if GROQ_API_KEY.startswith("your_key"):
    GROQ_API_KEY = ""
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
