from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from models import db, User, Ticket, bcrypt
from ml.engineer_recommendation import recommend_engineer
from ml.sla_monitor import check_sla
from ml.ticket_insights import analyze_tickets

admin = Blueprint("admin", __name__)


# Admin Dashboard
@admin.route("/admin/dashboard")
@login_required
def dashboard():

    if current_user.role != "admin":
        return "Access Denied: Admins only.", 403

    users = User.query.order_by(User.created_at.desc()).all()
    tickets = Ticket.query.order_by(Ticket.created_at.desc()).all()
    engineers = User.query.filter_by(role="engineer").all()

    # Dashboard Statistics
    total_tickets = len(tickets)

    open_tickets = sum(
        1 for ticket in tickets if ticket.status == "Open"
    )

    in_progress_tickets = sum(
        1 for ticket in tickets if ticket.status == "In Progress"
    )

    resolved_tickets = sum(
        1 for ticket in tickets if ticket.status == "Resolved"
    )

    total_employees = User.query.filter_by(role="employee").count()
    total_engineers = len(engineers)

    # Engineer Recommendations
    engineer_recommendations = {}

    for ticket in tickets:

        if ticket.status != "Resolved":

            engineer_recommendations[ticket.id] = recommend_engineer(
                ticket.category,
                engineers,
                tickets
            )

    # SLA Monitoring
    sla_results = {}

    for ticket in tickets:

        if ticket.status == "Resolved":

            sla_results[ticket.id] = {
                "sla_status": "Resolved",
                "remaining_hours": 0
            }

        else:
            sla_results[ticket.id] = check_sla(ticket)

    # SLA Escalation Alerts
    escalation_alerts = []

    for ticket in tickets:

        if ticket.status == "Resolved":
            continue

        sla_status = sla_results[ticket.id]["sla_status"]

        if sla_status in ["At Risk", "Breached"]:

            escalation_alerts.append({
                "ticket_id": ticket.id,
                "title": ticket.title,
                "priority": ticket.priority,
                "status": sla_status,
                "remaining_hours": sla_results[ticket.id]["remaining_hours"]
            })

    # Analytics: Tickets by Category
    category_counts = {
        "Hardware": 0,
        "Network": 0,
        "Software": 0,
        "Account/Access": 0,
        "Other": 0
    }

    for ticket in tickets:

        if ticket.category in category_counts:
            category_counts[ticket.category] += 1

    # Analytics: Tickets by Priority
    priority_counts = {
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0
    }

    for ticket in tickets:

        if ticket.priority in priority_counts:
            priority_counts[ticket.priority] += 1

    # Engineer Performance Analytics
    engineer_performance = []

    for engineer in engineers:

        assigned_tickets = [
            ticket for ticket in tickets
            if ticket.assigned_to == engineer.id
        ]

        resolved_by_engineer = sum(
            1 for ticket in assigned_tickets
            if ticket.status == "Resolved"
        )

        pending_by_engineer = sum(
            1 for ticket in assigned_tickets
            if ticket.status != "Resolved"
        )

        total_assigned = len(assigned_tickets)

        resolution_rate = (
            round((resolved_by_engineer / total_assigned) * 100, 2)
            if total_assigned > 0 else 0
        )

        engineer_performance.append({
            "engineer_id": engineer.id,
            "engineer_name": engineer.name,
            "total_assigned": total_assigned,
            "resolved": resolved_by_engineer,
            "pending": pending_by_engineer,
            "resolution_rate": resolution_rate
        })

    # Phase 11: Historical Ticket Insights
    ticket_insights = analyze_tickets(tickets)

    return render_template(
        "admin_dashboard.html",
        users=users,
        tickets=tickets,
        engineers=engineers,

        total_tickets=total_tickets,
        open_tickets=open_tickets,
        in_progress_tickets=in_progress_tickets,
        resolved_tickets=resolved_tickets,

        total_employees=total_employees,
        total_engineers=total_engineers,

        engineer_recommendations=engineer_recommendations,
        sla_results=sla_results,
        escalation_alerts=escalation_alerts,

        category_counts=category_counts,
        priority_counts=priority_counts,

        engineer_performance=engineer_performance,

        ticket_insights=ticket_insights
    )


# Create a new engineer account
@admin.route("/admin/engineers/create", methods=["POST"])
@login_required
def create_engineer():

    if current_user.role != "admin":
        return "Access Denied: Admins only.", 403

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    allowed_skills = [
        "Hardware",
        "Network",
        "Software",
        "Account/Access"
    ]

    selected_skills = request.form.getlist("skills")

    # Keep only valid, unique skills
    selected_skills = list(dict.fromkeys(
        skill for skill in selected_skills
        if skill in allowed_skills
    ))

    # Validate required fields
    if not name or not email or not password:
        flash("Please fill in all required fields.", "error")
        return redirect(url_for("admin.dashboard"))

    # Validate database field lengths
    if len(name) > 100:
        flash("Name cannot exceed 100 characters.", "error")
        return redirect(url_for("admin.dashboard"))

    if len(email) > 120:
        flash("Email cannot exceed 120 characters.", "error")
        return redirect(url_for("admin.dashboard"))

    # Validate password
    if len(password) < 8:
        flash("Password must contain at least 8 characters.", "error")
        return redirect(url_for("admin.dashboard"))

    # Validate skills
    if not selected_skills:
        flash("Select at least one valid technical skill.", "error")
        return redirect(url_for("admin.dashboard"))

    # Check duplicate email
    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        flash("An account with this email already exists.", "error")
        return redirect(url_for("admin.dashboard"))

    # Create engineer account
    new_engineer = User(
        name=name,
        email=email,
        role="engineer",
        skills=", ".join(selected_skills)
    )

    new_engineer.password = bcrypt.generate_password_hash(
        password
    ).decode("utf-8")

    db.session.add(new_engineer)
    db.session.commit()

    flash(
        f"Engineer account created successfully for {name}.",
        "success"
    )

    return redirect(url_for("admin.dashboard"))


# Admin assigns a ticket to an engineer
@admin.route("/admin/tickets/<int:ticket_id>/assign", methods=["POST"])
@login_required
def assign_ticket(ticket_id):

    if current_user.role != "admin":
        return "Access Denied: Admins only.", 403

    # Lock ticket while checking assignment
    ticket = Ticket.query.filter_by(
        id=ticket_id
    ).with_for_update().first_or_404()

    engineer_id = request.form.get("engineer_id", "").strip()

    # Validate engineer ID
    try:
        engineer_id = int(engineer_id)

        if engineer_id <= 0:
            raise ValueError

    except (ValueError, TypeError):
        flash("Invalid engineer selected.", "error")
        return redirect(url_for("admin.dashboard"))

    # Verify that the selected account is an engineer
    selected_engineer = User.query.filter_by(
        id=engineer_id,
        role="engineer"
    ).first()

    if not selected_engineer:
        flash("Invalid engineer selected.", "error")
        return redirect(url_for("admin.dashboard"))

    # Prevent assignment of resolved tickets
    if ticket.status == "Resolved":
        flash("Cannot assign a resolved ticket.", "error")
        return redirect(url_for("admin.dashboard"))

    # Assign or reassign ticket
    ticket.assigned_to = selected_engineer.id
    ticket.status = "In Progress"

    db.session.commit()

    flash(
        f"Ticket #{ticket.id} assigned to {selected_engineer.name}.",
        "success"
    )

    return redirect(url_for("admin.dashboard"))