from flask import Blueprint, request, redirect, url_for, flash, session
from flask_login import login_required, current_user

from models import db, Ticket
from ml.predict import predict_category
from ml.similarity import find_similar_tickets
from ml.priority import recommend_priority

tickets = Blueprint("tickets", __name__)


@tickets.route("/tickets/create", methods=["POST"])
@login_required
def create_ticket():

    # Only employees can create tickets
    if current_user.role != "employee":
        return "Access Denied: Employees only.", 403

    # Read and sanitize form inputs
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    selected_category = request.form.get("category", "").strip()
    priority = request.form.get("priority", "Medium").strip()

    allowed_categories = [
        "Network", "Hardware", "Software",
        "Account/Access", "Other"
    ]

    allowed_priorities = ["Low", "Medium", "High", "Critical"]

    # Validate required fields
    if not title or not description:
        flash("Please enter both title and description.", "error")
        return redirect(url_for("dashboard"))

    # Validate title length
    if len(title) > 200:
        flash("Ticket title cannot exceed 200 characters.", "error")
        return redirect(url_for("dashboard"))

    # Validate description length
    if len(description) > 5000:
        flash("Ticket description cannot exceed 5000 characters.", "error")
        return redirect(url_for("dashboard"))

    # Validate category
    if selected_category not in allowed_categories:
        flash("Invalid ticket category.", "error")
        return redirect(url_for("dashboard"))

    # Validate priority
    if priority not in allowed_priorities:
        flash("Invalid ticket priority.", "error")
        return redirect(url_for("dashboard"))

    # Feature 1: AI category prediction
    ai_result = predict_category(description)

    ai_category = ai_result["category"]
    confidence = ai_result["confidence"]

    # Feature 2: Confidence-based review recommendation
    if confidence >= 70:
        confidence_status = "High Confidence"
        confidence_message = "AI prediction is relatively confident."

    elif confidence >= 50:
        confidence_status = "Moderate Confidence"
        confidence_message = "Please verify the AI prediction."

    else:
        confidence_status = "Review Recommended"
        confidence_message = (
            "AI confidence is low. Manual review is recommended."
        )

    # Feature 3: AI priority recommendation
    recommended_priority = recommend_priority(description)

    # Feature 4: Find similar historical incidents
    historical_tickets = Ticket.query.all()

    similar_results = find_similar_tickets(
        title,
        description,
        historical_tickets
    )

    # Store similar incidents temporarily for dashboard display
    session["similar_ticket_results"] = similar_results

    # Create the ticket using the authenticated employee's ID
    ticket = Ticket(
        user_id=current_user.id,
        title=title,
        description=description,
        category=selected_category,
        priority=priority,
        status="Open"
    )

    db.session.add(ticket)
    db.session.commit()

    # Display AI recommendations
    flash(
        f"AI Category Recommendation: {ai_category} "
        f"({confidence}% confidence). "
        f"Confidence Status: {confidence_status}. "
        f"{confidence_message} "
        f"AI Priority Recommendation: {recommended_priority}. "
        f"Your selected category '{selected_category}' "
        f"and priority '{priority}' were saved.",
        "success"
    )

    return redirect(url_for("dashboard"))