def recommend_engineer(ticket_category, engineers, tickets):

    recommendations = []

    for engineer in engineers:

        # Get engineer's technical skills
        skills = [
            skill.strip().lower()
            for skill in (engineer.skills or "").split(",")
        ]

        # Check whether engineer has the required skill
        if ticket_category.lower() not in skills:
            continue

        # Count engineer's active tickets
        workload = sum(
            1 for ticket in tickets
            if ticket.assigned_to == engineer.id
            and ticket.status != "Resolved"
        )

        recommendations.append({
            "engineer_id": engineer.id,
            "engineer_name": engineer.name,
            "workload": workload
        })

    # Sort engineers by lowest workload
    recommendations.sort(
        key=lambda engineer: engineer["workload"]
    )

    return recommendations