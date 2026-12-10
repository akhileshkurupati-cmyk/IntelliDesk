from datetime import datetime, timedelta
from types import SimpleNamespace
from sla_monitor import check_sla


# Create sample tickets
tickets = [

    # Newly created critical ticket
    SimpleNamespace(
        id=1,
        priority="Critical",
        created_at=datetime.utcnow()
    ),

    # Critical ticket created 1 hour and 45 minutes ago
    SimpleNamespace(
        id=2,
        priority="Critical",
        created_at=datetime.utcnow() - timedelta(hours=1, minutes=45)
    ),

    # Critical ticket created 3 hours ago
    SimpleNamespace(
        id=3,
        priority="Critical",
        created_at=datetime.utcnow() - timedelta(hours=3)
    )
]


print("\nINTELLIDESK SLA MONITORING\n")

for ticket in tickets:

    result = check_sla(ticket)

    print("Ticket ID:", result["ticket_id"])
    print("Priority:", result["priority"])
    print("SLA Limit:", result["sla_hours"], "hours")
    print("Remaining Time:", result["remaining_hours"], "hours")
    print("SLA Status:", result["sla_status"])
    print("-" * 50)