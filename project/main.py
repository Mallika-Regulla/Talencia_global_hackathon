"""
main.py
-------
Command-line entrypoint for running the LangGraph workflow without the
Streamlit UI. Useful for quick testing / debugging during the hackathon.

Usage:
    python main.py "your request here"
"""

import sys
import json

from graph import get_graph
from state import init_state
from config import get_logger, APP_NAME

logger = get_logger(__name__)


def run_workflow(user_input: str) -> dict:
    """
    Run the full graph for a single user input and return the final state.

    Args:
        user_input: The raw user request.

    Returns:
        The final GraphState as a plain dict.
    """
    logger.info("Starting workflow for input: %r", user_input)

    graph = get_graph()
    initial_state = init_state(user_input)

    final_state = graph.invoke(initial_state)

    logger.info("Workflow complete. Agent trace: %s", final_state.get("agent_trace"))
    return final_state


def main() -> None:
    print(f"=== {APP_NAME} ===")

    if len(sys.argv) > 1:
        user_input = " ".join(sys.argv[1:])
    else:
        user_input = input("Enter your request: ")

    final_state = run_workflow(user_input)

    print("\n--- Agent Trace ---")
    print(" -> ".join(final_state.get("agent_trace", [])))

    if final_state.get("errors"):
        print("\n--- Errors ---")
        for err in final_state["errors"]:
            print(f"  - {err}")

    print("\n--- Final Response ---")
    print(final_state.get("final_response", "(no response generated)"))

    print("\n--- Full Final State (debug) ---")
    print(json.dumps(final_state, indent=2, default=str))


if __name__ == "__main__":
    main()
