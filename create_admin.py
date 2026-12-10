from getpass import getpass
from run import app
from models import db, User

with app.app_context():

    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()

    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not name or not email:
        print("Name and email cannot be empty.")

    elif len(password) < 8:
        print("Password must contain at least 8 characters.")

    elif password != confirm_password:
        print("Passwords do not match.")

    elif User.query.filter_by(email=email).first():
        print("An account with this email already exists.")

    else:
        admin_user = User(
            name=name,
            email=email,
            role="admin"
        )

        admin_user.set_password(password)

        db.session.add(admin_user)
        db.session.commit()

        print("Admin account created successfully!")