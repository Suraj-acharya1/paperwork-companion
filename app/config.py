"""Environment handling. A variable counts as 'not set' if empty or still a placeholder from .env.example."""
import os

def env(name, default=None):
    v = (os.environ.get(name) or "").strip()
    if not v or v.lower().startswith("your-") or "placeholder" in v.lower():
        return default
    return v

def bhashini_configured():
    return bool(env("BHASHINI_USER_ID") and env("BHASHINI_ULCA_API_KEY"))

def llm_configured():
    return bool(env("ANTHROPIC_API_KEY"))
