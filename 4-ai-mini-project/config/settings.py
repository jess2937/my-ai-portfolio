"""Application configuration, constants, and secure credential retrieval."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PROMPTS_DIR = BASE_DIR / "prompts"
SAMPLE_CSV_PATH = DATA_DIR / "inventory.csv"

# Load local .env if present (never overrides already-set environment variables)
load_dotenv(BASE_DIR / ".env", override=False)

APP_TITLE = "Inventory Reorder Advisor"
APP_SUBTITLE = "AI-13 · Smart Replenishment & Supplier Purchase Drafts"

# Exact mandatory schema from AI-13 specification
MANDATORY_COLUMNS: list[str] = [
    "sku",
    "product_name",
    "supplier",
    "stock_on_hand",
    "avg_daily_sales",
    "lead_time_days",
    "unit_cost",
]

# Configurable application assumption (not specified in the AI-13 brief)
DEFAULT_SAFETY_STOCK_DAYS: int = 3
MIN_SAFETY_STOCK_DAYS: int = 0
MAX_SAFETY_STOCK_DAYS: int = 30

# Groq model configuration
DEFAULT_GROQ_MODEL: str = "openai/gpt-oss-20b"
SUPPORTED_GROQ_MODELS: list[str] = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b"
]

# Glassmorphism UI palette
THEME_COLORS = {
    "bg_primary": "#080D1B",
    "bg_secondary": "#101A30",
    "accent_primary": "#7C83FF",
    "accent_secondary": "#38BDF8",
    "success": "#34D399",
    "warning": "#FBBF24",
    "danger": "#FB7185",
    "text_primary": "#F8FAFC",
    "text_muted": "#94A3B8",
}


def _read_streamlit_secret(key: str) -> Optional[str]:
    """Safely attempt to read a key from Streamlit secrets without failing outside Streamlit."""
    try:
        import streamlit as st  # local import keeps core/tests decoupled

        if hasattr(st, "secrets") and key in st.secrets:
            val = str(st.secrets[key]).strip()
            return val if val else None
    except Exception:
        return None
    return None


def get_groq_api_key() -> Optional[str]:
    """Retrieve GROQ_API_KEY from Streamlit secrets first, then environment variables."""
    secret_val = _read_streamlit_secret("GROQ_API_KEY")
    if secret_val and secret_val != "your_groq_api_key_here":
        return secret_val

    env_val = os.getenv("GROQ_API_KEY", "").strip()
    if env_val and env_val != "your_groq_api_key_here":
        return env_val
    return None


def get_groq_model() -> str:
    """Retrieve configured Groq model identifier from secrets, env, or default."""
    secret_val = _read_streamlit_secret("GROQ_MODEL")
    if secret_val:
        return secret_val
    env_val = os.getenv("GROQ_MODEL", "").strip()
    return env_val if env_val else DEFAULT_GROQ_MODEL
