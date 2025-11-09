"""
app_config.py
Manages configuration values like retry limits and backoff timings.
Loads from .env if available, otherwise uses defaults.
"""

import os
from dotenv import load_dotenv

# Load variables from the .env file (if present)
load_dotenv()

MAX_RETRIES = int(os.getenv("MAX_RETRIES", 3))
BACKOFF_BASE = int(os.getenv("BACKOFF_BASE", 2))

def show_config():
    """Prints current config for quick debugging."""
    print(f"Retries: {MAX_RETRIES}, Backoff Base: {BACKOFF_BASE}")
