RP Ticket Resolver Agent

An AI agent that reads SAP-style support tickets, finds the root cause, and suggests a fix. A human approves before anything changes.

Live app:https://erp-ticket-resolver-agent-k5cg5uvrxnse9xs4tuqgas.streamlit.app/

How it works:
Extract the order number from the ticket
Investigate the ERP data (orders, customers, stock)
Diagnose the root cause using real records
Reply to the user with the cause and fix
Human approves or escalates the fix


Key idea:
The root cause is found by code that checks real data, so the agent never makes up numbers. The AI model only writes the reply.

Tools used:
Streamlit (web app)
LangGraph (agent workflow)
Groq LLM (reply writing)
SQLite (ERP data)
Python, pandas
