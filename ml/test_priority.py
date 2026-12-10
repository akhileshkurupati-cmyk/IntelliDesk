from priority import recommend_priority

test_tickets = [
    "Production server is down",
    "My laptop is not turning on",
    "Office internet is very slow",
    "I need software installation",
    "Entire network is down"
]

print("\nINTELLIDESK PRIORITY RECOMMENDATION\n")

for description in test_tickets:

    priority = recommend_priority(description)

    print("Ticket:", description)
    print("AI Recommended Priority:", priority)
    print("-" * 50)