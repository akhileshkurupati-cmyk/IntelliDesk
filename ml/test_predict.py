from predict import predict_category

test_tickets = [
    # Hardware
    "My laptop is not turning on",
    "The computer screen is flickering",
    "My keyboard and mouse have stopped working",

    # Network
    "Office WiFi is not working",
    "The internet connection keeps disconnecting",
    "I cannot connect to the company network",

    # Software
    "Microsoft Excel crashes when I open it",
    "I am unable to install the required application",
    "The software keeps showing an error",

    # Account/Access
    "I forgot my company password",
    "My employee account is locked",
    "I need permission to access the company portal"
]

print("\n========== INTELLIDESK AI CLASSIFIER TEST ==========\n")

for ticket in test_tickets:

    result = predict_category(ticket)

    print("Ticket:", ticket)
    print("AI Category:", result["category"])
    print("Confidence:", result["confidence"], "%")
    print("-" * 60)