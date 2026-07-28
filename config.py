import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
PROMPTS_DIR = BASE_DIR / "prompts"
PAPER_CACHE_DIR = DATA_DIR / "paper_cache"
DB_PATH = DATA_DIR / "coscientist.db"

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-v4-flash")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")

SEMANTIC_SCHOLAR_API_KEY = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "")
NCBI_API_KEY = os.getenv("NCBI_API_KEY", "")
NCBI_EMAIL = os.getenv("NCBI_EMAIL", "ai-coscientist@example.com")

MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "2"))
PAPERS_PER_SEARCH = int(os.getenv("PAPERS_PER_SEARCH", "5"))
