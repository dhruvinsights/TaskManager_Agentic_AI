import os
from dotenv import load_dotenv

load_dotenv()

TASKS_DB_PATH = "data/tasks.json"
CHART_OUTPUT_DIR = "data/charts"

# LLM Configuration - Default to Llama (no API key needed)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "llama")  # "openai" or "llama"

# OpenAI Configuration (optional, only if LLM_PROVIDER="openai")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", None)
LLM_MODEL = os.getenv("LLM_MODEL", "openai:gpt-4o")

# Llama Configuration (default)
LLAMA_MODEL_PATH = os.getenv("LLAMA_MODEL_PATH", None)  # Auto-detected if None
LLAMA_N_CTX = int(os.getenv("LLAMA_N_CTX", "4096"))
LLAMA_N_THREADS = int(os.getenv("LLAMA_N_THREADS", "4"))
LLAMA_MODEL_NAME = os.getenv("LLAMA_MODEL_NAME", "llama-3.3-70b-instruct")

EMAIL_CONFIG = {
    "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
    "smtp_port": int(os.getenv("SMTP_PORT", "587")),
    "email_address": os.getenv("EMAIL_ADDRESS", ""),
    "email_password": os.getenv("EMAIL_PASSWORD", ""),
}

