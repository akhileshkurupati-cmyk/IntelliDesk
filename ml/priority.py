
def contains_keywords(text, keywords):
    return any(
        all(word in text.split() for word in keyword.split())
        for keyword in keywords
    )


def recommend_priority(description):

    text = description.lower()

    critical_keywords = [
        "server down",
        "production down",
        "production server",
        "system outage",
        "entire network down",
        "security breach",
        "data loss",
        "all users affected",
        "business stopped"
    ]

    high_keywords = [
        "not working",
        "cannot access",
        "unable to login",
        "completely stopped",
        "system crash",
        "laptop not turning on",
        "network disconnected"
    ]

    medium_keywords = [
        "slow",
        "intermittent",
        "frequently disconnects",
        "performance issue",
        "sometimes",
        "delayed"
    ]

    if contains_keywords(text, critical_keywords):
        return "Critical"

    elif contains_keywords(text, high_keywords):
        return "High"

    elif contains_keywords(text, medium_keywords):
        return "Medium"

    else:
        return "Low"