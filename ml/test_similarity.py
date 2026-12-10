from types import SimpleNamespace
from similarity import find_similar_tickets


# Sample historical tickets
historical_tickets = [

    SimpleNamespace(
        id=1,
        title="Laptop overheating",
        description="My laptop becomes very hot during use",
        category="Hardware",
        priority="High",
        status="Resolved"
    ),

    SimpleNamespace(
        id=2,
        title="Slow internet",
        description="Office internet connection is extremely slow",
        category="Network",
        priority="Medium",
        status="Open"
    ),

    SimpleNamespace(
        id=3,
        title="Computer heating problem",
        description="My computer gets hot and the fan makes noise",
        category="Hardware",
        priority="High",
        status="Resolved"
    ),

    SimpleNamespace(
        id=4,
        title="Password issue",
        description="Unable to login because I forgot my password",
        category="Account/Access",
        priority="Low",
        status="Resolved"
    ),

    SimpleNamespace(
        id=5,
        title="Laptop fan noise",
        description="Laptop fan is making unusual noise",
        category="Hardware",
        priority="Medium",
        status="Open"
    )
]


# New ticket
new_description = "My laptop is getting extremely hot"


# Find similar tickets
results = find_similar_tickets(
    new_description,
    historical_tickets
)


print("\nINTELLIDESK SIMILAR INCIDENT DETECTION\n")

print("New Ticket:", new_description)

print("\nSimilar Historical Tickets:\n")

for ticket in results:

    print("Ticket ID:", ticket["id"])
    print("Title:", ticket["title"])
    print("Category:", ticket["category"])
    print("Similarity:", ticket["similarity"], "%")
    print("Status:", ticket["status"])
    print("-" * 50)