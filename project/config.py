"""
config.py
---------
Centralized configuration for the project.

This is the ONLY place you should need to touch to:
  - Swap LLM providers (Gemini -> OpenAI -> Anthropic -> local model, etc.)
  - Change model names / temperature / API keys
  - Add new global settings (timeouts, max retries, feature flags)

Design goal: every agent imports `get_llm()` from here instead of
instantiating its own LLM client. That way, switching providers is a
one-line change instead of an 8-file refactor.
"""

import os
import logging
from dotenv import load_dotenv

# Load environment variables from a .env file if present.
load_dotenv()

# ---------------------------------------------------------------------------
# Logging configuration (shared across the whole app)
# ---------------------------------------------------------------------------
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger instance for a given module name."""
    return logging.getLogger(name)


# ---------------------------------------------------------------------------
# LLM configuration
# ---------------------------------------------------------------------------
# Provider switch. Currently supports "gemini". Add more branches in
# get_llm() below if you need to swap to another provider mid-hackathon.
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")

GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY", os.getenv("GEMINI_API_KEY", ""))
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.3"))


def get_llm(temperature: float = None):
    """
    Factory function that returns a LangChain-compatible chat model.

    Every agent should call `get_llm()` instead of instantiating its own
    model. This keeps provider-switching centralized to this one function.

    Args:
        temperature: Optional override for sampling temperature.

    Returns:
        A LangChain chat model instance (e.g., ChatGoogleGenerativeAI).
    """
    temp = LLM_TEMPERATURE if temperature is None else temperature

    if LLM_PROVIDER == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        if not GEMINI_API_KEY:
            raise EnvironmentError(
                "GOOGLE_API_KEY / GEMINI_API_KEY is not set. "
                "Please set it in your .env file or environment."
            )

        return ChatGoogleGenerativeAI(
            model=GEMINI_MODEL,
            google_api_key=GEMINI_API_KEY,
            temperature=temp,
            convert_system_message_to_human=True,
        )

    # ------------------------------------------------------------------
    # To add another provider (example: OpenAI), uncomment and adapt:
    #
    # elif LLM_PROVIDER == "openai":
    #     from langchain_openai import ChatOpenAI
    #     return ChatOpenAI(
    #         model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    #         api_key=os.getenv("OPENAI_API_KEY"),
    #         temperature=temp,
    #     )
    # ------------------------------------------------------------------

    raise ValueError(f"Unsupported LLM_PROVIDER: {LLM_PROVIDER}")


# ---------------------------------------------------------------------------
# Misc app-level settings
# ---------------------------------------------------------------------------
APP_NAME = os.getenv("APP_NAME", "Hackathon LangGraph Template")
MAX_AGENT_RETRIES = int(os.getenv("MAX_AGENT_RETRIES", "2"))
