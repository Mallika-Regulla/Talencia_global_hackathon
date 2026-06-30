"""
agents/agent1.py
-----------------
ROLE (placeholder): Intake / Request Understanding Agent

Typical responsibility in most domains:
    - Parse and understand the raw user_input.
    - Extract structured intent / entities / requirements.
    - Populate `state["domain_context"]` with the parsed fields that
      downstream agents will rely on.

HACKATHON CUSTOMIZATION:
    Rename this file/function to match your first pipeline step
    (e.g., `intent_classifier.py`, `symptom_extractor.py`,
    `query_parser.py`). Update the prompt below to reflect your domain.
"""

from state import GraphState
from config import get_llm, get_logger
from tools.utils import safe_invoke_llm, set_intermediate

logger = get_logger(__name__)

AGENT_NAME = "agent1"


def run(state: GraphState) -> GraphState:
    """
    Execute Agent 1's logic.

    Args:
        state: Current GraphState.

    Returns:
        Updated GraphState.
    """
    logger.info("[%s] starting", AGENT_NAME)
    state["current_agent"] = AGENT_NAME

    try:
        llm = get_llm()

        # ------------------------------------------------------------
        # TODO (hackathon): Replace this prompt with your real task.
        # ------------------------------------------------------------
        prompt = (
            "You are a helpful assistant. Restate the user's request "
            "clearly and extract any key requirements as bullet points.\n\n"
            f"User request: {state.get('user_input', '')}"
        )

        result = safe_invoke_llm(llm, prompt, agent_name=AGENT_NAME)

        if not result:
            state["errors"] = [f"{AGENT_NAME}_error: LLM call failed"]
        else:
            set_intermediate(state, AGENT_NAME, result)
            state["messages"] = [{"role": "assistant", "content": f"[{AGENT_NAME}] {result}"}]

        state["agent_trace"] = [AGENT_NAME]

    except Exception as exc:  # noqa: BLE001
        logger.exception("[%s] failed", AGENT_NAME)
        state["errors"] = [f"{AGENT_NAME}_error: {exc}"]

    logger.info("[%s] finished", AGENT_NAME)
    return state
