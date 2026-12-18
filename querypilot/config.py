"""Application settings sourced from environment variables."""
import os
from pathlib import Path

DATABASE_PATH=Path(os.getenv("DATABASE_PATH","data/sales.db"))
OLLAMA_BASE_URL=os.getenv("OLLAMA_BASE_URL","http://localhost:11434")
OLLAMA_MODEL=os.getenv("OLLAMA_MODEL","qwen2.5:3b")
DEMO_MODE=os.getenv("DEMO_MODE","false").lower()=="true"
MAX_RETRIES=max(0,min(int(os.getenv("MAX_RETRIES","2")),2))
QUERY_TIMEOUT_SECONDS=max(1,int(os.getenv("QUERY_TIMEOUT_SECONDS","5")))
