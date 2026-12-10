from datetime import datetime, timedelta


# SLA time limits (in hours)
SLA_LIMITS = {
    "Critical": 2,
    "High": 8,
    "Medium": 24,
    "Low": 48
}


def check_sla(ticket):

    # Get SLA limit based on ticket priority
    sla_hours = SLA_LIMITS.get(ticket.priority, 24)

    # Calculate deadline
    deadline = ticket.created_at + timedelta(hours=sla_hours)

    # Calculate remaining time
    remaining_time = deadline - datetime.utcnow()

    # Check SLA status
    if remaining_time.total_seconds() <= 0:

        sla_status = "Breached"
        remaining_hours = 0

    else:

        remaining_hours = round(
            remaining_time.total_seconds() / 3600, 2
        )

        if remaining_hours <= sla_hours * 0.25:
            sla_status = "At Risk"
        else:
            sla_status = "Within SLA"

    return {
        "ticket_id": ticket.id,
        "priority": ticket.priority,
        "sla_hours": sla_hours,
        "deadline": deadline,
        "remaining_hours": remaining_hours,
        "sla_status": sla_status
    }