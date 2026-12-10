from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from models import db, User

auth = Blueprint("auth", __name__)


# Redirect users according to their role
def redirect_to_dashboard(role):

    if role == "admin":
        return redirect(url_for("admin.dashboard"))

    elif role == "engineer":
        return redirect(url_for("engineer.dashboard"))

    return redirect(url_for("dashboard"))


# Employee Login
@auth.route("/employee-login", methods=["GET", "POST"])
def employee_login():

    if current_user.is_authenticated:

        if current_user.role == "employee":
            return redirect_to_dashboard(current_user.role)

        logout_user()

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):

            if user.role != "employee":
                flash("This account is not an employee account.", "error")

            else:
                login_user(user)
                return redirect_to_dashboard(user.role)

        else:
            flash("Invalid email or password.", "error")

    return render_template("employee_login.html")


# Engineer Login
@auth.route("/engineer-login", methods=["GET", "POST"])
def engineer_login():

    if current_user.is_authenticated:

        if current_user.role == "engineer":
            return redirect_to_dashboard(current_user.role)

        logout_user()

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):

            if user.role != "engineer":
                flash("This account is not an engineer account.", "error")

            else:
                login_user(user)
                return redirect_to_dashboard(user.role)

        else:
            flash("Invalid email or password.", "error")

    return render_template("engineer_login.html")


# Employee Registration
@auth.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect_to_dashboard(current_user.role)

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email already registered.", "error")
            return redirect(url_for("auth.register"))

        new_user = User(
            name=name,
            email=email,
            role="employee"
        )

        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please login.", "success")

        return redirect(url_for("auth.login"))

    return render_template("register.html")


# General Login
@auth.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect_to_dashboard(current_user.role)

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):

            if user.role not in ["employee", "engineer", "admin"]:
                flash("Invalid account role.", "error")
                return redirect(url_for("auth.login"))

            login_user(user)

            return redirect_to_dashboard(user.role)

        flash("Invalid email or password.", "error")

    return render_template("login.html")


# Admin Login
@auth.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if current_user.is_authenticated:

        if current_user.role == "admin":
            return redirect_to_dashboard(current_user.role)

        logout_user()

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):

            if user.role == "admin":
                login_user(user)
                return redirect_to_dashboard(user.role)

            flash("This login is only for administrators.", "error")

        else:
            flash("Invalid email or password.", "error")

    return render_template("admin_login.html")


# Logout - POST request with CSRF protection
@auth.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash("You have been logged out.", "success")

    return redirect(url_for("auth.login"))