import json
import streamlit as st
from dotenv import load_dotenv
from agent import ROOT, Store, run_agent

load_dotenv()
st.set_page_config(page_title="Support Desk | Agent", page_icon="🧭", layout="wide")
st.caption("SHRUTI SINGH / APPLIED AI PORTFOLIO")
st.title("Support Desk")
st.write("A bounded tool-using workflow with visible decisions and a human approval gate.")
st.info("Local simulation. No real customers, payments, authentication, or refunds. You play the support reviewer.")
with st.sidebar:
    mode = st.selectbox("Planner", ["scripted", "openai"])
    st.caption("Scripted mode is deterministic; OpenAI mode uses an LLM to choose tools and may incur API charges.")
    st.markdown("**Try an order**\n- 1042: eligible refund\n- 1043: outside window\n- 1044: shipped\n- 1045: belongs to another demo customer\n- 1046: non-refundable item")
    max_steps = st.slider("Maximum tool calls", 1, 10, 5)
message = st.text_input("Customer request", "Please refund order 1042")


def execute(approved_order=None):
    store = Store(ROOT / "demo.sqlite3")
    try:
        return run_agent(message, store, mode=mode, approved_order=approved_order, max_steps=max_steps)
    finally:
        store.close()


if st.button("Run assistant", type="primary"):
    with st.spinner("Running workflow..."):
        st.session_state.run = execute()
        st.session_state.request = (message, mode, max_steps)
if "run" in st.session_state and st.session_state.request == (message, mode, max_steps):
    result = st.session_state.run
    if result["status"] == "approval_required":
        order = result["result"]["order_id"]
        st.warning(f"Order {order} is eligible. A human must approve the simulated refund.")
        if st.button(f"As reviewer, approve simulated refund for {order}"):
            st.session_state.run = execute(approved_order=order)
            st.rerun()
    st.subheader(f"Outcome: {result['status'].replace('_', ' ')}")
    st.json(result["result"])
    st.subheader("Execution trace")
    for event in result["trace"]:
        with st.expander(f"Step {event['step']}: {event['tool']}", expanded=True):
            st.json(event)
    st.download_button("Download trace", json.dumps(result, indent=2), "agent-trace.json", "application/json")
elif "run" in st.session_state:
    st.caption("Request or settings changed. Run the assistant again to create a fresh approval request.")
