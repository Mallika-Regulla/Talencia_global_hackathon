"""
agents/agent5.py
----------
ROLE (placeholder): Validation / Compliance Agent

Typical responsibility in most domains:
    Check the plan against constraints, rules, or business logic (budget limits, policy compliance, feasibility, safety, etc.).

HACKATHON CUSTOMIZATION:
    Rename this file/function to match this pipeline step in your domain.
    Update the prompt below to reflect the real task.
"""

from state import GraphState
from config import get_llm, get_logger
from tools.utils import safe_invoke_llm, set_intermediate, get_intermediate

logger = get_logger(__name__)

AGENT_NAME = "agent5"
PREVIOUS_AGENT = "agent4"


def run(state: GraphState) -> GraphState:
    """
    Execute Agent5's logic.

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
            "Validate the plan from agent4 against any constraints present in domain_context and flag issues.\n\n"
            f"Original user request: {state.get('user_input', '')}\n"
            f"Previous step output: {previous_output}\n"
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
