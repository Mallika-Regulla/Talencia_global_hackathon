"""
agents/supervisor.py
---------------------
The Supervisor Agent is responsible for orchestration/routing decisions.

In this template, the default flow is a simple linear pipeline:
    Supervisor -> Agent1 -> Agent2 -> ... -> Agent8 -> END

But the Supervisor is also where you'd add CONDITIONAL routing logic if
your hackathon problem needs branching, e.g.:
    - Skip agents that aren't relevant to the user's request.
    - Route back to an earlier agent if validation fails.
    - Dynamically decide agent order based on intent classification.

HOW TO CUSTOMIZE:
  1. Replace `decide_next_step()`'s logic with your own routing rules
     (e.g., classify user intent with the LLM, then pick the next agent).
  2. Update `graph.py`'s conditional edges to match any new routing keys
     you introduce here.
"""

from state import GraphState
from config import get_logger

logger = get_logger(__name__)

# Ordered list of agent node names. The Supervisor uses this to drive the
# default linear pipeline. Change the order / contents to match your
# hackathon's required workflow.
AGENT_SEQUENCE = [
    "agent1",
    "agent2",
    "agent3",
    "agent4",
    "agent5",
    "agent6",
    "agent7",
    "agent8",
]


def supervisor_node(state: GraphState) -> GraphState:
    """
    Supervisor entry node. Initializes routing and decides the first step.

    This node runs once at the start of the workflow (after START), and
    can also be re-entered if you wire up conditional loops back to it.

    Args:
        state: Current GraphState.

    Returns:
        Updated GraphState with `next_step` set to the first agent to run.
    """
    logger.info("Supervisor activated. Determining next step.")

    try:
        next_step = decide_next_step(state)
        state["next_step"] = next_step
        state["current_agent"] = "supervisor"
        state["agent_trace"] = ["supervisor"]
        logger.info("Supervisor routing to: %s", next_step)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Supervisor encountered an error")
        state["errors"] = [f"supervisor_error: {exc}"]
        # Fail-safe: route to the first agent anyway so the graph can
        # continue rather than dead-ending.
        state["next_step"] = AGENT_SEQUENCE[0]

    return state


def decide_next_step(state: GraphState) -> str:
    """
    Core routing logic. Replace this with smarter decision-making if your
    use case needs dynamic / conditional routing instead of a fixed
    pipeline.

    Example upgrade (intent-based routing):
        from config import get_llm
        llm = get_llm()
        intent = llm.invoke(f"Classify intent: {state['user_input']}")
        if "refund" in intent.content.lower():
            return "agent3"  # skip straight to a relevant agent
        return AGENT_SEQUENCE[0]

    Args:
        state: Current GraphState.

    Returns:
        The name of the next node to execute.
    """
    # Default behavior: always start the linear pipeline at agent1.
    return AGENT_SEQUENCE[0]


def route_after_agent(state: GraphState, completed_agent: str) -> str:
    """
    Generic helper used by conditional edges in graph.py to determine what
    comes after a given agent finishes. Encodes the linear pipeline order,
    but can be replaced with branching logic per agent.

    Args:
        state: Current GraphState.
        completed_agent: Name of the agent that just finished.

    Returns:
        Name of the next node ("agentN" or "end").
    """
    try:
        idx = AGENT_SEQUENCE.index(completed_agent)
    except ValueError:
        logger.warning("Unknown agent '%s' in route_after_agent; ending workflow.", completed_agent)
        return "end"

    if idx + 1 < len(AGENT_SEQUENCE):
        return AGENT_SEQUENCE[idx + 1]
    return "end"
