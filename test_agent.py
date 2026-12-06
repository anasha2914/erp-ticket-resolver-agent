from agent.graph import resolve_ticket

tickets = [
    "Delivery not getting created for SO-5001",
    "Sales order SO-5002 blocked",
    "Printer not working",
]
for t in tickets:
    r = resolve_ticket(t)
    print("TICKET:", t)
    print("  Root cause:", r["root_cause"])
    print("  Fix:", r["fix"])
    print("  Reply:", r["reply"])
    print()