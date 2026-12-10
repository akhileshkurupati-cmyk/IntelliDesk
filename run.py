import os
from pathlib import Path

from flask import Flask, render_template, session
from flask_login import LoginManager, login_required, current_user
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv
from sqlalchemy import URL

from models import db, User, Ticket

from app.routes.auth import auth
from app.routes.tickets import tickets
from app.routes.engineer import engineer
from app.routes.admin import admin


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env", override=True)


app = Flask(__name__)


# Security Configuration
secret_key = os.getenv("SECRET_KEY")

if not secret_key:
    raise RuntimeError("SECRET_KEY is missing from the .env file.")

app.config["SECRET_KEY"] = secret_key

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
)

app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024


# CSRF Protection
csrf = CSRFProtect(app)


# Database Configuration
database_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME", "intellidesk")
)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True
}


db.init_app(app)


# Login Manager
login_manager = LoginManager()

login_manager.init_app(app)

login_manager.login_view = "auth.login"


@login_manager.user_loader
def load_user(user_id):

    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return None

    return db.session.get(User, user_id)


# Register Blueprints
app.register_blueprint(auth)
app.register_blueprint(tickets)
app.register_blueprint(engineer)
app.register_blueprint(admin)


# Home Page
@app.route("/")
def home():
    return render_template("portals.html")


# Employee Dashboard
@app.route("/dashboard")
@login_required
def dashboard():

    if current_user.role != "employee":
        return "This dashboard is currently available only to employees.", 403

    employee_tickets = Ticket.query.filter_by(
        user_id=current_user.id
    ).order_by(Ticket.created_at.desc()).all()

    similar_tickets = session.pop(
        "similar_ticket_results",
        []
    )

    return render_template(
        "dashboard.html",
        tickets=employee_tickets,
        similar_tickets=similar_tickets
    )


# Start Application
if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    debug_mode = (
        os.getenv("FLASK_DEBUG", "false").lower() == "true"
    )

    app.run(debug=debug_mode)