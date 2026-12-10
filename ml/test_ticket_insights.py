from ticket_insights import analyze_tickets


# Create sample historical tickets
class SampleTicket:

    def __init__(self, title, description, category):
        self.title = title
        self.description = description
        self.category = category


sample_tickets = [

    SampleTicket(
        "Laptop overheating",
        "My laptop becomes extremely hot during work.",
        "Hardware"
    ),

    SampleTicket(
        "Laptop overheating",
        "The laptop fan is making noise and the device gets hot.",
        "Hardware"
    ),

    SampleTicket(
        "WiFi connection issue",
        "Office WiFi keeps disconnecting.",
        "Network"
    ),

    SampleTicket(
        "WiFi connection issue",
        "Internet connection is very slow.",
        "Network"
    ),

    SampleTicket(
        "Software installation problem",
        "Unable to install Microsoft Office.",
        "Software"
    ),

    SampleTicket(
        "Password reset",
        "I cannot access my employee account.",
        "Account/Access"
    ),

    SampleTicket(
        "Laptop screen problem",
        "My laptop display is flickering.",
        "Hardware"
    )

]


# Analyse tickets
results = analyze_tickets(sample_tickets)


print("\n========== INTELLIDESK TICKET INSIGHTS ==========\n")

print("Total Tickets Analysed:", results["total_analyzed"])

print("\n1. MOST COMMON PROBLEMS")

for problem in results["common_problems"]:
    print(problem["problem"], "-", problem["count"], "reports")


print("\n2. RECURRING INCIDENTS")

for incident in results["recurring_incidents"]:
    print(incident["problem"], "-", incident["count"], "reports")


print("\n3. COMMON KEYWORDS")

for keyword in results["common_keywords"]:
    print(keyword["keyword"], "-", keyword["count"], "occurrences")


print("\n4. CATEGORY ANALYSIS")

for category in results["category_insights"]:
    print(
        category["category"],
        "-",
        category["count"],
        "tickets (",
        category["percentage"],
        "%)"
    )


print("\n5. AI SUPPORT RECOMMENDATIONS")

for recommendation in results["recommendations"]:
    print("-", recommendation)