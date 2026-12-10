from types import SimpleNamespace
from engineer_recommendation import recommend_engineer

# Sample engineers
engineers = [
    SimpleNamespace(
        id=1,
        name="Engineer A",
        skills="Hardware,Network"
    ),
    SimpleNamespace(
        id=2,
        name="Engineer B",
        skills="Hardware,Software"
    ),
    SimpleNamespace(
        id=3,
        name="Engineer C",
        skills="Hardware,Network,Software"
    )
]

# Sample existing tickets
tickets = [
    SimpleNamespace(assigned_to=1, status="Open"),
    SimpleNamespace(assigned_to=1, status="In Progress"),
    SimpleNamespace(assigned_to=2, status="Open"),
]

# New ticket category
ticket_category = "Hardware"

# Get recommendations
results = recommend_engineer(
    ticket_category,
    engineers,
    tickets
)

print("\nINTELLIDESK INTELLIGENT ENGINEER RECOMMENDATION\n")

for engineer in results:
    print("Engineer:", engineer["engineer_name"])
    print("Active Tickets:", engineer["workload"])
    print("-" * 50)