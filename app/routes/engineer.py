from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from models import db, Ticket

engineer = Blueprint("engineer", __name__)


# Engineer Dashboard
@engineer.route("/engineer/dashboard")
@login_required
def dashboard():

    if current_user.role != "engineer":
        return "Access Denied: Engineers only.", 403

    all_tickets = Ticket.query.order_by(
        Ticket.created_at.desc()
    ).all()

    my_tickets = Ticket.query.filter_by(
        assigned_to=current_user.id
    ).order_by(Ticket.created_at.desc()).all()

    return render_template(
        "engineer_dashboard.html",
        all_tickets=all_tickets,
        my_tickets=my_tickets
    )


# Accept a ticket
@engineer.route("/engineer/tickets/<int:ticket_id>/accept", methods=["POST"])
@login_required
def accept_ticket(ticket_id):

    if current_user.role != "engineer":
        return "Access Denied: Engineers only.", 403

    # Lock the ticket while checking and assigning it
    ticket = Ticket.query.filter_by(
        id=ticket_id
    ).with_for_update().first_or_404()

    if ticket.assigned_to is not None:
        flash("This ticket has already been assigned.", "error")

    elif ticket.status != "Open":
        flash("Only open tickets can be accepted.", "error")

    else:
        ticket.assigned_to = current_user.id
        ticket.status = "In Progress"

        db.session.commit()

        flash("Ticket accepted successfully!", "success")

    return redirect(url_for("engineer.dashboard"))


# Update ticket status and resolution notes
@engineer.route("/engineer/tickets/<int:ticket_id>/update", methods=["POST"])
@login_required
def update_ticket(ticket_id):

    if current_user.role != "engineer":
        return "Access Denied: Engineers only.", 403

    ticket = Ticket.query.filter_by(
        id=ticket_id
    ).with_for_update().first_or_404()

    # Verify ticket ownership
    if ticket.assigned_to != current_user.id:
        return "You are not assigned to this ticket.", 403

    # Prevent modification of resolved tickets
    if ticket.status == "Resolved":
        flash("Resolved tickets cannot be modified.", "error")
        return redirect(url_for("engineer.dashboard"))

    status = request.form.get("status", "").strip()
    notes = request.form.get("resolution_notes", "").strip()

    # Validate status
    if status not in ["In Progress", "Resolved"]:
        flash("Invalid ticket status.", "error")

    # Resolution notes are mandatory
    elif status == "Resolved" and not notes:
        flash("Please enter resolution notes before resolving.", "error")

    # Limit resolution notes
    elif len(notes) > 5000:
        flash("Resolution notes cannot exceed 5000 characters.", "error")

    else:

        ticket.status = status

        if status == "Resolved":
            ticket.resolution_notes = notes

        db.session.commit()

        flash("Ticket updated successfully!", "success")

    return redirect(url_for("engineer.dashboard"))