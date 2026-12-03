# Support Desk · LangGraph Support Agent

A local customer-support simulation showing bounded tool selection, policy enforcement, human approval, idempotent writes, and visible execution traces. All orders are synthetic; no payment service is connected.

## Two explicit modes

| Mode | Decision maker | API key |
| --- | --- | --- |
| `scripted` (default) | Deterministic planner for reproducible examples | No |
| `openai` | LLM chooses from validated tool actions through LangGraph | Yes |

Scripted mode is a workflow demonstration, not an autonomous LLM agent. In LLM mode the planner selects tools adaptively, but the application owns identity, approval, policy checks, and the step budget. Customer-facing outcomes are taken from verified tool results rather than model assertions.

## Features

- LangGraph plan → tool → observation loop.
- `lookup_order`, `check_refund_eligibility`, and `request_refund` tools.
- SQLite records with parameterized queries and a per-order unique refund record.
- A simulated refund can be recorded only after explicit reviewer approval.
- Every refund request rechecks eligibility, even if the planner skipped the eligibility tool.
- Cross-customer lookup protection with a trusted demo customer identity.
- Order IDs must appear in the request; unknown tools and extra arguments are rejected.
- Tool-call budget, planner-error handling, tool-error handling, and trace export.

## Run locally (Python 3.12)

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Then:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The interface identifies you as the local reviewer. First run `Please refund order 1042`; the workflow should request approval. Then use the reviewer button to record the simulated refund. A repeated approval returns `already_refunded` rather than recording a second refund.

## CLI examples

```bash
python agent.py "Please refund order 1042"
python agent.py "Please refund order 1042" --approve-order 1042
python agent.py "Where is order 1044?"
python agent.py "Please refund order 1043"
```

`--approve-order` is a trusted local operator input. A customer message saying "I approve" cannot set it. It is not a substitute for authenticated reviewer permissions in a real service.

## Synthetic fixtures

| Order | Condition | Refund behavior |
| --- | --- | --- |
| 1042 | Delivered 10 days ago | Eligible, needs approval |
| 1043 | Delivered 45 days ago | Outside the 30-day window |
| 1044 | Shipped, not delivered | Ineligible |
| 1045 | Owned by another demo customer | Not disclosed |
| 1046 | Non-refundable item | Ineligible |

The synthetic policy has three machine-checkable conditions: delivered, within 30 days, refundable item. It does not attempt to model real merchant or insurance policy.

## Workflow

```mermaid
flowchart TD
    A[Customer request] --> B[Planner and action validation]
    B -->|Supported action| C[Tool execution]
    B -->|Invalid or exhausted| F[Human handoff]
    C --> D{Verified outcome}
    D -->|More evidence needed| B
    D -->|Approval required| E[Local human reviewer]
    D -->|Terminal result| G[Result and trace]
    E -->|Approve exact order and rerun| B
```

Approval is implemented as a deliberate two-run application gate, not LangGraph durable interrupts. The graph does not persist a conversation checkpoint. Each approved run revalidates policy from SQLite.

## Optional LLM mode

Copy `.env.example` to `.env` and set your own `OPENAI_API_KEY`. Choose `openai` in the interface, or:

```bash
python agent.py "Please refund order 1042" --mode openai
```

The API receives the request and tool observations; use only synthetic examples. Calls can incur charges. The default model is configurable through `OPENAI_MODEL`. The planner uses schema-constrained JSON and the same application validation as scripted mode.

Live model calls were not run during preparation. The app is not claiming a measured LLM success rate. Tests inject faulty planner actions to check application controls independently of a model.

## Tests and evaluations

```bash
python -m unittest discover -s tests -v
python evaluate.py
```

Tests cover approval, idempotency, expired and non-refundable orders, customer boundaries, invalid actions, planner failures, data-store failures, and repeated-action loops. `evaluate.py` writes nine scripted scenario traces to `reports/scenario-evaluation.json`.

The scenario pass rate is not an LLM benchmark, containment rate, production safety guarantee, or customer satisfaction measure.

## Limitations and next experiments

- Local-only simulation with a fixed customer identity, not authenticated multi-user software.
- The local reviewer UI and CLI are trusted; do not expose this app publicly as a real refund service.
- Approval state is not a durable signed authorization; no role-based permissions or expiry.
- No live payments, shipping, telephony, RAG, or claims integration.
- No free-form final LLM answer: results remain structured to prevent fabricated action claims.
- Requests are capped at 4000 characters and at most ten tool calls; model context/cost optimization needs separate measurement.
- No guarantee that an LLM will follow the intended tool order, but refund policy and approval are checked inside the tool.
- Next: evaluate LLM decisions on a held-out set, implement authenticated approval and durable graph state, and add independent outcome audits.

The local database is created on first run and ignored by Git. To reset fixtures, stop the app and delete only its generated `demo.sqlite3` file.

## Attribution

Independent, AI-assisted portfolio demo prepared for Shruti Singh. Not employer work, not a customer deployment. Review and extend the implementation before describing personal contributions in an interview.

References: [LangGraph StateGraph](https://reference.langchain.com/python/langgraph/graph/state/StateGraph), [OpenAI API](https://developers.openai.com/api/reference/python/resources/chat), [Python SQLite](https://docs.python.org/3/library/sqlite3.html).
