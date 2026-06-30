"""
agents/agent8.py
----------
ROLE (placeholder): Final Review / Delivery Agent

Typical responsibility in most domains:
    Perform a final quality check and assemble the final_response that gets shown to the user.

HACKATHON CUSTOMIZATION:
    Rename this file/function to match this pipeline step in your domain.
    Update the prompt below to reflect the real task.
"""

from state import GraphState
from config import get_llm, get_logger
from tools.utils import safe_invoke_llm, set_intermediate, get_intermediate

logger = get_logger(__name__)

AGENT_NAME = "agent8"
PREVIOUS_AGENT = "agent7"


def run(state: GraphState) -> GraphState:
    """
    Execute Agent8's logic.

    Args:
        state: Current GraphState.

    Returns:
        Updated GraphState.
    """
    logger.info("[%s] starting", AGENT_NAME)
    state["current_agent"] = AGENT_NAME

    try:
        llm = get_llm()

        # Pull prior agent's output from the shared scratchpad, if any.
        previous_output = get_intermediate(state, PREVIOUS_AGENT, default="")

        # ------------------------------------------------------------
        # TODO (hackathon): Replace this prompt with your real task.
        # ------------------------------------------------------------
        prompt = (
            "Review the formatted content from agent7, finalize it, and write it into state['final_response']. Also set state['is_complete'] = True.\n\n"
            f"Original user request: {state.get('user_input', '')}\n"
            f"Previous step output: {previous_output}\n"
        )

        result = safe_invoke_llm(llm, prompt, agent_name=AGENT_NAME)

        if not result:
            state["errors"] = [f"{AGENT_NAME}_error: LLM call failed"]
        else:
            set_intermediate(state, AGENT_NAME, result)
            state["messages"] = [{"role": "assistant", "content": f"[{AGENT_NAME}] {result}"}]
            # Final agent: write the final_response and mark complete.
            state["final_response"] = result
            state["is_complete"] = True

        state["agent_trace"] = [AGENT_NAME]

    except Exception as exc:  # noqa: BLE001
        logger.exception("[%s] failed", AGENT_NAME)
        state["errors"] = [f"{AGENT_NAME}_error: {exc}"]

    logger.info("[%s] finished", AGENT_NAME)
    return state
