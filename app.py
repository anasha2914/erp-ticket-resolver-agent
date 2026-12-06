import html
import os
from datetime import datetime

import pandas as pd
import streamlit as st

from data.seed_db import DB_PATH, seed

if not os.path.exists(DB_PATH):
    seed()

from agent import tools
from agent.graph import resolve_ticket

st.set_page_config(page_title="ERP Ticket Resolver Agent", page_icon="🛠️", layout="wide")

# ---------- Styling ----------
st.markdown("""
<style>
.block-container {padding-top: 1.5rem; max-width: 1200px;}
.hero {background: linear-gradient(120deg, #4F46E5 0%, #7C3AED 55%, #06B6D4 100%);
       padding: 28px 32px; border-radius: 18px; color: white; margin-bottom: 22px;
       box-shadow: 0 10px 30px rgba(79,70,229,.25);}
.hero h1 {margin: 0; font-size: 2rem; color: white;}
.hero p {margin: 6px 0 0 0; opacity: .92; font-size: 1.02rem;}
.badge {display:inline-block; background: rgba(255,255,255,.18); padding: 3px 12px;
        border-radius: 999px; font-size: .78rem; margin-right: 6px; margin-top: 12px;}
.card {background: white; border-radius: 14px; padding: 18px 20px; margin-bottom: 14px;
       border: 1px solid #E5E7EB; box-shadow: 0 2px 8px rgba(17,24,39,.04);}
.card h4 {margin: 0 0 6px 0; font-size: .8rem; letter-spacing: .06em; text-transform: uppercase; color: #6B7280;}
.card p {margin: 0; font-size: 1.05rem; line-height: 1.5; color: #111827;}
.card.red {border-left: 5px solid #EF4444;}
.card.green {border-left: 5px solid #10B981;}
.card.blue {border-left: 5px solid #3B82F6;}
.pill {display:inline-block; padding: 2px 12px; border-radius: 999px; font-size: .8rem; font-weight: 600;}
.pill.open {background:#FEF3C7; color:#92400E;}
.pill.done {background:#D1FAE5; color:#065F46;}
.steps {display:flex; gap:8px; flex-wrap:wrap; margin: 4px 0 16px 0;}
.step {background:#EEF2FF; color:#3730A3; padding: 6px 14px; border-radius: 999px; font-size:.85rem; font-weight:600;}
.step.done {background:#D1FAE5; color:#065F46;}
div.stButton > button {border-radius: 10px; font-weight: 600;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🛠️ ERP Ticket Resolver Agent</h1>
  <p>An AI agent that investigates SAP-style support tickets, finds the root cause and proposes a fix. A human approves before anything changes.</p>
  <span class="badge">LangGraph agent</span><span class="badge">Human in the loop</span><span class="badge">Real ERP data checks</span>
</div>
""", unsafe_allow_html=True)

if "log" not in st.session_state:
    st.session_state["log"] = []


def card(title, text, color=""):
    st.markdown(f'<div class="card {color}"><h4>{html.escape(title)}</h4><p>{html.escape(text)}</p></div>',
                unsafe_allow_html=True)


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("### How the agent works")
    st.markdown("1. **Extract** the order number\n2. **Investigate** ERP data\n3. **Diagnose** the root cause\n4. **Reply** to the user\n5. **Human approves** the fix")
    st.divider()
    st.markdown("### Design choices")
    st.caption("Root cause is found by code checking real records, so the agent never invents numbers. "
               "The LLM only writes the reply. Nothing changes without human approval.")
    st.write("LLM:", "🟢 Groq connected" if os.getenv("GROQ_API_KEY") else "⚪ Offline mode (templates)")

tab_desk, tab_log = st.tabs(["🎫 Ticket desk", "📋 Decision log"])

# ---------- Ticket desk ----------
with tab_desk:
    tickets = tools.get_tickets()
    left, right = st.columns([1, 1.5], gap="large")

    with left:
        st.markdown("#### Open tickets")
        by_label = {f"{t['ticket_id']} · {t['title']}": t for t in tickets}
        label = st.selectbox("Pick a ticket", list(by_label), label_visibility="collapsed")
        t = by_label[label]
        done = any(row["Ticket"] == t["ticket_id"] for row in st.session_state["log"])
        pill = '<span class="pill done">Resolved</span>' if done else '<span class="pill open">Open</span>'
        st.markdown(f"""<div class="card"><h4>Ticket {html.escape(t['ticket_id'])}</h4>
            <p><b>{html.escape(t['title'])}</b></p>
            <p style="margin-top:8px;font-size:.92rem;color:#6B7280">Raised by {html.escape(t['reporter'])} &nbsp; {pill}</p></div>""",
                    unsafe_allow_html=True)
        if st.button("🤖  Run agent", type="primary", use_container_width=True):
            with st.spinner("Agent is investigating the ERP data..."):
                st.session_state["result"] = resolve_ticket(t["title"])
                st.session_state["result_for"] = t["ticket_id"]

    with right:
        result = st.session_state.get("result")
        if not result or st.session_state.get("result_for") != t["ticket_id"]:
            st.markdown("""<div class="card" style="text-align:center;padding:60px 20px;">
                <p style="font-size:2.2rem">🕵️</p>
                <p style="color:#6B7280">Select a ticket and click <b>Run agent</b>.<br>The investigation will appear here.</p></div>""",
                        unsafe_allow_html=True)
        else:
            st.markdown('<div class="steps"><span class="step done">✓ Extract</span><span class="step done">✓ Investigate</span>'
                        '<span class="step done">✓ Diagnose</span><span class="step done">✓ Reply</span></div>',
                        unsafe_allow_html=True)
            card("Root cause", result["root_cause"], "red")
            card("Proposed fix", result["fix"], "green")
            card("Reply to the user", result["reply"], "blue")

            order, cust, stock = result.get("order"), result.get("customer"), result.get("stock") or []
            if order:
                st.markdown("#### Evidence the agent checked")
                m1, m2, m3 = st.columns(3)
                m1.metric("Order", order["so_id"])
                m2.metric("Qty ordered", f"{order['qty']:.0f}")
                m3.metric("Order value", f"₹{order['value']:,.0f}")
                c1, c2 = st.columns(2)
                with c1:
                    st.caption(f"Credit used by {cust['name']}")
                    after = cust["credit_used"] + order["value"]
                    st.progress(min(after / cust["credit_limit"], 1.0))
                    st.caption(f"₹{cust['credit_used']:,.0f} + this order = ₹{after:,.0f} of ₹{cust['credit_limit']:,.0f} limit")
                with c2:
                    st.caption(f"Stock of {order['material_id']} by plant (order needs {order['qty']:.0f})")
                    st.bar_chart(pd.DataFrame(stock).set_index("plant")["quantity"], height=170, color="#4F46E5")

            st.markdown("#### Human review")
            comment = st.text_input("Reviewer comment (optional)", placeholder="e.g. Approved, customer confirmed payment")
            a, b = st.columns(2)
            if a.button("✅  Approve fix", use_container_width=True):
                st.session_state["log"].append({"Time": datetime.now().strftime("%H:%M:%S"), "Ticket": t["ticket_id"],
                                                "Decision": "Approved", "Root cause": result["root_cause"], "Comment": comment})
                st.toast("Fix approved and sent for execution", icon="✅")
                st.rerun()
            if b.button("❌  Reject & escalate", use_container_width=True):
                st.session_state["log"].append({"Time": datetime.now().strftime("%H:%M:%S"), "Ticket": t["ticket_id"],
                                                "Decision": "Escalated", "Root cause": result["root_cause"], "Comment": comment})
                st.toast("Escalated to SAP consultant", icon="⚠️")
                st.rerun()

# ---------- Decision log ----------
with tab_log:
    log = st.session_state["log"]
    n_ok = sum(r["Decision"] == "Approved" for r in log)
    k1, k2, k3 = st.columns(3)
    k1.metric("Tickets handled", len(log))
    k2.metric("Fixes approved", n_ok)
    k3.metric("Approval rate", f"{(n_ok / len(log) * 100) if log else 0:.0f}%")
    if log:
        st.dataframe(pd.DataFrame(log), hide_index=True, use_container_width=True)
    else:
        st.info("No decisions yet. Run the agent on a ticket and approve or reject its fix.")