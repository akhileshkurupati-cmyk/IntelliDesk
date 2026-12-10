from getpass import getpass

from run import app
from models import db, User


with app.app_context():

    print("\n=== Create Engineer Account ===")

    name = input("Enter engineer name: ").strip()
    email = input("Enter engineer email: ").strip().lower()

    if not name or not email:
        print("Name and email are required.")
        raise SystemExit

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        print("An account with this email already exists.")
        raise SystemExit

    password = getpass("Enter password: ")
    confirm_password = getpass("Confirm password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        raise SystemExit

    if password != confirm_password:
        print("Passwords do not match.")
        raise SystemExit

    engineer = User(
        name=name,
        email=email,
        role="engineer"
    )

    engineer.set_password(password)

    db.session.add(engineer)
    db.session.commit()

    print("\nEngineer account created successfully!")