"""
tools/utils.py
---------------
Generic helper utilities shared across agents:
  - Safe LLM invocation with retry + error capture
  - Helpers for reading/writing into the GraphState's intermediate_data
  - JSON-safe parsing helpers for LLM outputs
"""

import json
import re
from typing import Any, Dict, Optional

from config import get_logger, MAX_AGENT_RETRIES

logger = get_logger(__name__)


def safe_invoke_llm(llm, prompt: str, agent_name: str = "agent") -> str:
    """
    Invoke an LLM with basic retry logic and error handling.

    Args:
        llm: A LangChain chat model (from config.get_llm()).
        prompt: The prompt string to send.
        agent_name: Name of the calling agent, used for logging.

    Returns:
        The LLM's text response. Returns an empty string on repeated failure
        (callers should check for this and populate state["errors"]).
    """
    last_error: Optional[Exception] = None

    for attempt in range(1, MAX_AGENT_RETRIES + 1):
        try:
            logger.info("[%s] LLM call attempt %d/%d", agent_name, attempt, MAX_AGENT_RETRIES)
            response = llm.invoke(prompt)
            # ChatModel responses expose `.content`
            content = getattr(response, "content", str(response))
            return content
        except Exception as exc:  # noqa: BLE001 - we want to catch everything here
            last_error = exc
            logger.warning("[%s] LLM call failed on attempt %d: %s", agent_name, attempt, exc)

    logger.error("[%s] LLM call failed after %d attempts: %s", agent_name, MAX_AGENT_RETRIES, last_error)
    return ""


def extract_json(text: str) -> Dict[str, Any]:
    """
    Best-effort extraction of a JSON object from an LLM response that may
    contain extra prose, markdown fences, etc.

    Args:
        text: Raw LLM output that is expected to contain JSON.

    Returns:
        Parsed dict, or an empty dict if parsing fails.
    """
    if not text:
        return {}

    # Strip markdown code fences if present.
    cleaned = re.sub(r"```(json)?", "", text).strip()

    # Try direct parse first.
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Fall back to extracting the first {...} block.
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            logger.warning("Failed to parse JSON from LLM output: %s", text[:200])

    return {}


def set_intermediate(state: Dict[str, Any], agent_name: str, payload: Any) -> None:
    """
    Write an agent's intermediate output into state["intermediate_data"]
    under its own namespace, avoiding collisions between agents.

    Args:
        state: The current GraphState (mutated in place).
        agent_name: Namespace key (typically the agent's name).
        payload: Any JSON-serializable payload to store.
    """
    if "intermediate_data" not in state or state["intermediate_data"] is None:
        state["intermediate_data"] = {}
    state["intermediate_data"][agent_name] = payload


def get_intermediate(state: Dict[str, Any], agent_name: str, default: Any = None) -> Any:
    """Read a previous agent's intermediate output by namespace."""
    return state.get("intermediate_data", {}).get(agent_name, default)
