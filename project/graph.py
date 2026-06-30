"""
graph.py
--------
Wires up the LangGraph StateGraph: nodes, edges, and conditional routing.

DEFAULT FLOW:
    START -> Supervisor -> Agent1 -> Agent2 -> ... -> Agent8 -> END

HOW TO CUSTOMIZE:
    - To add/remove agents: add/remove imports below, register them as
      nodes, and update agents/supervisor.py's AGENT_SEQUENCE list.
    - To add branching: replace the simple `route_after_agent` calls with
      your own conditional functions (they just need to return a string
      key that matches one of the edges registered with add_conditional_edges).
"""

from langgraph.graph import StateGraph, START, END

from state import GraphState
from config import get_logger

from agents.supervisor import supervisor_node, route_after_agent
from agents import agent1, agent2, agent3, agent4, agent5, agent6, agent7, agent8

logger = get_logger(__name__)

# Map of agent name -> module, used to keep node registration and routing
# DRY. Add/remove entries here when you add/remove agents.
AGENT_MODULES = {
    "agent1": agent1,
    "agent2": agent2,
    "agent3": agent3,
    "agent4": agent4,
    "agent5": agent5,
    "agent6": agent6,
    "agent7": agent7,
    "agent8": agent8,
}


def build_graph():
    """
    Construct and compile the LangGraph workflow.

    Returns:
        A compiled LangGraph graph (callable via .invoke() / .stream()).
    """
    logger.info("Building LangGraph workflow")

    workflow = StateGraph(GraphState)

    # ------------------------------------------------------------------
    # Register nodes
    # ------------------------------------------------------------------
    workflow.add_node("supervisor", supervisor_node)
    for name, module in AGENT_MODULES.items():
        workflow.add_node(name, module.run)

    # ------------------------------------------------------------------
    # Entry point: START -> Supervisor
    # ------------------------------------------------------------------
    workflow.add_edge(START, "supervisor")

    # ------------------------------------------------------------------
    # Supervisor routes to the first agent via conditional edge.
    # This makes it trivial to add dynamic/branching logic later inside
    # `decide_next_step()` in agents/supervisor.py without touching this
    # file again.
    # ------------------------------------------------------------------
    supervisor_routes = {name: name for name in AGENT_MODULES}
    supervisor_routes["end"] = END

    workflow.add_conditional_edges(
        "supervisor",
        lambda state: state.get("next_step", "agent1"),
        supervisor_routes,
    )

    # ------------------------------------------------------------------
    # Each agent routes to the next agent in sequence (linear pipeline by
    # default). Replace the lambda with custom branching logic per agent
    # if your hackathon problem needs it.
    # ------------------------------------------------------------------
    agent_names = list(AGENT_MODULES.keys())
    for name in agent_names:
        routes = {n: n for n in agent_names}
        routes["end"] = END

        workflow.add_conditional_edges(
            name,
            lambda state, completed=name: route_after_agent(state, completed),
            routes,
        )

    compiled = workflow.compile()
    logger.info("Graph compiled successfully")
    return compiled


# A module-level singleton so app.py / main.py don't recompile the graph
# on every call.
_compiled_graph = None


def get_graph():
    """Return a cached, compiled instance of the workflow graph."""
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph
