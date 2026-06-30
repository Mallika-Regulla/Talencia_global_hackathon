# Hackathon LangGraph Template

A **generic, reusable, domain-agnostic** multi-agent template built with
**LangGraph** + **LangChain** + **Google Gemini**. Designed so that once
the hackathon problem statement is revealed, you only need to:

1. Rename the 8 placeholder agents to match your real pipeline steps.
2. Edit each agent's prompt to do the real task.
3. Add any APIs/tools you need (in `tools/`).

...without touching the graph wiring, state management, or UI.

---

## Project Structure

```
project/
│
├── app.py              # Streamlit UI
├── main.py              # CLI entrypoint
├── state.py              # Shared GraphState (TypedDict)
├── graph.py              # LangGraph wiring (nodes + edges)
├── config.py              # LLM factory + logging + settings
├── requirements.txt
├── .env.example
│
├── agents/
│   ├── supervisor.py      # Routing/orchestration logic
│   ├── agent1.py ... agent8.py   # 8 placeholder pipeline agents
│
├── tools/
│   ├── search.py          # Generic search/retrieval placeholder
│   ├── utils.py           # Safe LLM invocation, JSON parsing, state helpers
│
└── README.md
```

---

## Architecture

```
START
  │
  ▼
Supervisor  ──(routes)──►  Agent1 → Agent2 → Agent3 → Agent4
                              → Agent5 → Agent6 → Agent7 → Agent8 → END
```

- **GraphState** (`state.py`) is a `TypedDict` shared by every node.
  Every agent function has the identical signature:
  `def run(state: GraphState) -> GraphState`.
- **Supervisor** (`agents/supervisor.py`) decides the next node. By
  default it's a fixed linear pipeline, but `decide_next_step()` and
  `route_after_agent()` are the two functions to edit if you need
  conditional / branching routing.
- **Agents 1–8** are placeholders representing common pipeline stages
  (intake, research, analysis, planning, validation, generation,
  formatting, final review). Each is a separate file so you can rename,
  reorder, delete, or duplicate them freely.
- **tools/** holds reusable helpers: `search.py` for any external
  search/API integration, `utils.py` for safe LLM calls + state helpers.
- **config.py** is the single place that constructs the LLM client. To
  switch providers (e.g., Gemini → OpenAI), edit `get_llm()` only.

---

## Setup

### 1. Clone / copy this template

```bash
cd project
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set your Gemini API key:

```
GOOGLE_API_KEY=your_actual_key_here
```

Get a key from [Google AI Studio](https://aistudio.google.com/app/apikey).

### 5. Run via CLI

```bash
python main.py "Plan a 3-day trip to Goa under $500"
```

### 6. Run the Streamlit UI

```bash
streamlit run app.py
```

Open the local URL Streamlit prints (usually `http://localhost:8501`).

---

## Adapting to Your Hackathon Problem (do this when the problem drops)

1. **Define your domain fields** in `state.py` under
   `domain_context` (or add explicit typed fields if you prefer strict typing).

2. **Rename the 8 agents** to match your real pipeline. For each
   `agents/agentN.py`:
   - Rename the file (optional but recommended for clarity).
   - Update the docstring at the top describing its role.
   - Replace the `prompt = (...)` block with your real task/prompt.
   - If the agent needs a tool (search, API, DB), import it from `tools/`.

3. **Update `agents/supervisor.py`**:
   - `AGENT_SEQUENCE` — reorder/rename to match your new agent files.
   - `decide_next_step()` — add conditional logic if your flow needs
     branching (e.g., skip agents based on intent).

4. **Update `graph.py`** only if you:
   - Added/removed agents (update `AGENT_MODULES` dict).
   - Need non-linear branching (edit the conditional edge routing keys).

5. **Add new tools** under `tools/` as needed (e.g., `tools/weather.py`,
   `tools/database.py`) and import them inside the relevant agent.

6. **Swap the LLM provider** (if needed) by editing `config.py`'s
   `get_llm()` function — every agent automatically picks up the change.

That's it — the orchestration, state management, error handling,
logging, and UI all remain unchanged.

---

## Key Design Decisions

- **Uniform agent signature**: every agent takes/returns `GraphState`,
  making agents interchangeable, reorderable, and easy to test in
  isolation.
- **Intermediate data namespacing**: agents write their outputs into
  `state["intermediate_data"][agent_name]` instead of arbitrary top-level
  fields, preventing collisions and making debugging easy (see the
  Streamlit state viewer).
- **Centralized LLM factory**: `config.get_llm()` is the only place that
  knows about the LLM provider, so switching providers is a one-line
  change.
- **Error isolation**: each agent wraps its logic in try/except and
  appends to `state["errors"]` instead of crashing the whole graph,
  letting partial pipelines still produce a usable result.
- **Conditional edges everywhere**: even though the default flow is
  linear, every transition (Supervisor→Agent1, AgentN→AgentN+1) is a
  *conditional* edge, so introducing branching later requires no
  structural rewiring — just changing what the routing function returns.

---

## Troubleshooting

- **`EnvironmentError: GOOGLE_API_KEY / GEMINI_API_KEY is not set`** —
  make sure you copied `.env.example` to `.env` and filled in a real key.
- **Streamlit shows no live updates** — `graph.stream()` yields per-node
  updates; make sure you're running `streamlit run app.py` (not `python app.py`).
- **Agent errors but workflow continues** — by design. Check
  `state["errors"]` (shown in both CLI output and the Streamlit sidebar)
  to debug which agent failed without losing the rest of the trace.

---

## License

Use freely for your hackathon. No warranty, ship fast. 🚀
