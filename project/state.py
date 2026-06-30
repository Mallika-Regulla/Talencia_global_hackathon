"""
state.py
--------
Defines the shared GraphState that flows through every node in the graph.

DESIGN PRINCIPLE:
Every agent receives the *entire* state dict and returns a (partial or full)
updated state dict. LangGraph merges the returned dict into the existing
state. This keeps every agent's signature identical:

    def agent_fn(state: GraphState) -> GraphState: ...

To adapt this template to your hackathon problem:
  - Add/rename fields under "Domain-specific fields" section.
  - Keep the "Core orchestration fields" untouched unless you know you need to.
"""

from typing import TypedDict, List, Dict, Any, Optional, Annotated
import operator


class GraphState(TypedDict, total=False):
    """
    Shared state object passed between all nodes in the LangGraph workflow.

    Using `total=False` means no field is strictly required to be present
    at all times -- agents can populate fields incrementally as the
    workflow progresses.
    """

    # -------------------------------------------------------------------
    # Core orchestration fields (generic - rarely need to change these)
    # -------------------------------------------------------------------

    # The original user input / query that kicked off the workflow.
    user_input: str

    # Free-form conversation / message history. Use `operator.add` so that
    # LangGraph appends new messages instead of overwriting the list.
    messages: Annotated[List[Dict[str, Any]], operator.add]

    # Name of the next node the Supervisor wants to route to.
    # Used for conditional edges out of the Supervisor node.
    next_step: str

    # Name of the agent currently processing (useful for logging/UI).
    current_agent: str

    # Running log of which agents have executed, in order.
    agent_trace: Annotated[List[str], operator.add]

    # Generic scratchpad for any intermediate data agents want to share.
    # Keyed by agent name -> arbitrary payload. Avoids polluting the
    # top-level state with dozens of one-off fields.
    intermediate_data: Dict[str, Any]

    # Collected errors (if any agent fails, it logs here instead of
    # crashing the whole graph).
    errors: Annotated[List[str], operator.add]

    # The final, user-facing response produced at the end of the workflow.
    final_response: str

    # Flag the Supervisor / UI can check to know the workflow is complete.
    is_complete: bool

    # -------------------------------------------------------------------
    # Domain-specific fields (RENAME / ADD these per hackathon problem)
    # -------------------------------------------------------------------
    # Example placeholders -- replace with whatever your domain needs.
    # e.g. for travel: "destination", "budget", "dates"
    # e.g. for healthcare: "patient_symptoms", "diagnosis_candidates"
    # e.g. for finance: "portfolio", "risk_profile"
    domain_context: Dict[str, Any]


def init_state(user_input: str) -> GraphState:
    """
    Helper to construct a fresh, well-formed GraphState from raw user input.

    Args:
        user_input: The raw query/request from the user.

    Returns:
        A GraphState dict ready to be passed into the compiled graph.
    """
    return GraphState(
        user_input=user_input,
        messages=[{"role": "user", "content": user_input}],
        next_step="",
        current_agent="",
        agent_trace=[],
        intermediate_data={},
        errors=[],
        final_response="",
        is_complete=False,
        domain_context={},
    )
