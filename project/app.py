"""
app.py
------
Streamlit front-end for the LangGraph workflow.

Features:
    - Text input box + submit button for the user's request.
    - Live display of the evolving GraphState as agents execute
      (via graph.stream()).
    - Final response display.
    - Sidebar with run metadata (agent trace, errors).

Run with:
    streamlit run app.py
"""

import json
import streamlit as st

from graph import get_graph
from state import init_state
from config import APP_NAME, get_logger

logger = get_logger(__name__)

st.set_page_config(page_title=APP_NAME, layout="wide")

st.title(APP_NAME)
st.caption("Generic LangGraph multi-agent template — swap prompts/agents per problem statement.")

# ---------------------------------------------------------------------------
# Session state setup (Streamlit reruns the whole script on every interaction,
# so we persist the latest run's data in st.session_state).
# ---------------------------------------------------------------------------
if "final_state" not in st.session_state:
    st.session_state.final_state = None
if "state_history" not in st.session_state:
    st.session_state.state_history = []

# ---------------------------------------------------------------------------
# Input section
# ---------------------------------------------------------------------------
with st.form("user_input_form"):
    user_input = st.text_area(
        "Enter your request",
        placeholder="Type the user request / problem input here...",
        height=120,
    )
    submitted = st.form_submit_button("Submit")

# ---------------------------------------------------------------------------
# Layout: left = live state stream, right = final response / sidebar info
# ---------------------------------------------------------------------------
left_col, right_col = st.columns([1, 1])

if submitted:
    if not user_input.strip():
        st.warning("Please enter a request before submitting.")
    else:
        graph = get_graph()
        initial_state = init_state(user_input)

        st.session_state.state_history = []

        with left_col:
            st.subheader("Live Graph State")
            state_placeholder = st.empty()

        try:
            final_state = None
            # graph.stream() yields incremental state updates per node,
            # which lets us show progress in real time.
            for step_output in graph.stream(initial_state):
                # step_output is a dict like {"<node_name>": <partial_state>}
                for node_name, node_state in step_output.items():
                    st.session_state.state_history.append((node_name, node_state))
                    final_state = node_state

                with left_col:
                    state_placeholder.json(
                        json.loads(json.dumps(st.session_state.state_history[-1][1], default=str))
                    )

            st.session_state.final_state = final_state

        except Exception as exc:  # noqa: BLE001
            logger.exception("Error running workflow")
            st.error(f"Workflow failed: {exc}")

# ---------------------------------------------------------------------------
# Final response + debug panels
# ---------------------------------------------------------------------------
with right_col:
    st.subheader("Final Response")
    if st.session_state.final_state:
        response = st.session_state.final_state.get("final_response", "")
        if response:
            st.success(response)
        else:
            st.info("No final_response was set yet. Check agent_trace / errors below.")

        st.markdown("**Agent Trace**")
        st.write(" → ".join(st.session_state.final_state.get("agent_trace", [])))

        errors = st.session_state.final_state.get("errors", [])
        if errors:
            st.markdown("**Errors**")
            for err in errors:
                st.error(err)
    else:
        st.info("Submit a request to see the final response here.")

# ---------------------------------------------------------------------------
# Full state history (debug / demo purposes)
# ---------------------------------------------------------------------------
with st.expander("Full Node-by-Node State History (debug)"):
    for node_name, node_state in st.session_state.state_history:
        st.markdown(f"**Node: `{node_name}`**")
        st.json(json.loads(json.dumps(node_state, default=str)))
