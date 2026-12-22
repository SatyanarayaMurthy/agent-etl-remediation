# ETL Quality Remediation Agent

**Level:** Advanced · Agentic AI portfolio

Profile a batch, detect invalid values and duplicate keys, propose conservative repairs and reconcile output.

## Architecture

JSON case → bounded planner → allowlisted ready tools → observations and trace → audited result.

The offline baseline is deterministic tool orchestration, not an LLM. The optional local Ollama model selects from tools whose dependencies are satisfied. Invalid or unavailable selections fall back safely; tool implementations, dependency constraints and budgets remain authoritative. No external action is performed.

Inspect agent.py for tool contracts, domain rules, dependency graph and outputs. The demo input is a fictional, reproducible JSON fixture; edit the case to explore counterexamples.

## Run

Python 3.12 recommended. CLI has no third-party dependency.

    python agent.py
    python -m unittest -v test_agent

Output: output/result.json with tool trace and observations.

Optional interactive UI:

    python -m pip install -r requirements.txt
    streamlit run app.py

Optional LLM planner: install [Ollama](https://docs.ollama.com/quickstart), start its local server and pull a suitable model. Then use python agent.py --model YOUR_INSTALLED_MODEL. The model receives the case and permitted tools via localhost; do not use sensitive real inputs. Model choice is optional, never required for tests.

## Evaluation and scope

- Domain-specific expected output and edge conditions.
- Execution budget, invalid planner selection, alternate valid ordering, complete trace.
- GitHub Actions executes CLI and unit tests.
- Never silently imputes amounts or commits a repair; conflicts are quarantined.
- Offline evaluation does not establish live LLM quality, production readiness, or real-world benchmark accuracy.
- AI-assisted educational implementation; understand and adapt the code before interviews.

## Reliability checks

Install the UI requirements before running the full test suite. The planner rejects non-finite JSON and invalid budgets; malformed tool observations are not committed to state. The Streamlit UI exposes execution status and handles invalid JSON. CI runs both domain and interface tests. The optional local model is not required for the offline tests.

    python -m pip install -r requirements.txt
    python -m unittest -v
