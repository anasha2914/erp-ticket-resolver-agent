import os
import re
from typing import TypedDict
from dotenv import load_dotenv
from langgraph.graph import END, StateGraph
from agent import tools
load_dotenv()

class TicketState(TypedDict, total=False):
    ticket: str
    so_id: str
    order: dict
    customer: dict
    stock: list
    root_cause: str
    fix: str
    reply: str

def extract(state):
    found=re.findall(r"SO-\d+", state["ticket"])
    return {"so_id": found[0] if found else""}

def investigate(state):
    order = tools.get_sales_order(state["so_id"])
    if not order:
        return {"order": None}
    return {
        "order": order,
        "customer": tools.get_customer(order["customer_id"]),
        "stock": tools.get_stock(order["material_id"]),
    }

def diagnose(state):
    order = state.get("order")
    customer = state.get("customer")
    stock = state.get("stock", [])

    if not order:
        return {"root_cause": "No sales order found in the ticket.",
                "fix": "Escalate to SAP consultant."}

    # Check 1: credit limit
    if customer["credit_used"] + order["value"] > customer["credit_limit"]:
        return {"root_cause": f"Credit limit exceeded for {customer['name']}.",
                "fix": "Credit controller releases the block (VKM3)."}

    # Check 2: stock at the order's plant
    here = next((s for s in stock if s["plant"] == order["plant"]), None)
    have = here["quantity"] if here else 0
    if have < order["qty"]:
        need = order["qty"] - have
        donor = next((s for s in stock
                      if s["plant"] != order["plant"] and s["quantity"] >= need), None)
        if donor:
            return {"root_cause": f"Only {have:.0f} units at {order['plant']}, order needs {order['qty']:.0f}.",
                    "fix": f"Transfer {need:.0f} units from plant {donor['plant']} (MIGO 301)."}
        return {"root_cause": "Not enough stock in any plant.",
                "fix": "Create urgent purchase order."}

    return {"root_cause": "No issue found in ERP data.",
            "fix": "Escalate to SAP consultant."}

def reply(state):
    text = f"Hi, we checked your ticket. Root cause: {state['root_cause']} Fix: {state['fix']}"
    if os.getenv("GROQ_API_KEY"):
        try:
            from langchain_groq import ChatGroq
            llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
            text = llm.invoke(
                "Write a short polite reply (max 60 words) to a business user about their SAP ticket. "
                "Use ONLY these facts, do not invent numbers.\n"
                f"Root cause: {state['root_cause']}\nFix: {state['fix']}"
            ).content
        except Exception as e:
            print("LLM failed, using template:", e)
    return {"reply": text}
# ---------- 3. GRAPH: connect the steps ----------
g = StateGraph(TicketState)
g.add_node("extract", extract)
g.add_node("investigate", investigate)
g.add_node("diagnose", diagnose)
g.add_node("reply", reply)

g.set_entry_point("extract")
g.add_edge("extract", "investigate")
g.add_edge("investigate", "diagnose")
g.add_edge("diagnose", "reply")
g.add_edge("reply", END)

graph = g.compile()


def resolve_ticket(ticket_text):
    return graph.invoke({"ticket": ticket_text})
