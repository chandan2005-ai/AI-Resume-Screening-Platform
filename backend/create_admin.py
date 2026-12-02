"""Create an administrator. Run from backend/: python create_admin.py.

ADMIN_NAME, ADMIN_EMAIL and ADMIN_PASSWORD may be set in backend/.env.
Leave any field blank there to enter it interactively (password input is hidden).
"""

import getpass
import os
import re
import sys

from app import create_app
from app.extensions import db
from app.models import User

EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def _value_or_prompt(env_name, prompt, hidden=False):
    configured = os.getenv(env_name, "")
    if configured:
        return configured if hidden else configured.strip()
    return getpass.getpass(prompt) if hidden else input(prompt).strip()


def main():
    app = create_app()
    print("Create a TalentMatch administrator account")
    print("Credentials are read from backend/.env when the corresponding fields are filled in.")

    name = _value_or_prompt("ADMIN_NAME", "Full name: ")
    email = _value_or_prompt("ADMIN_EMAIL", "Email address: ").lower()
    configured_password = bool(os.getenv("ADMIN_PASSWORD", ""))
    password = _value_or_prompt("ADMIN_PASSWORD", "Password (at least 12 characters): ", hidden=True)

    if not name or len(name) > 120:
        print("Name is required and must be 120 characters or fewer.", file=sys.stderr)
        return 1
    if not EMAIL_PATTERN.fullmatch(email) or len(email) > 255:
        print("Enter a valid email address.", file=sys.stderr)
        return 1
    if len(password) < 12:
        print("Use an administrator password with at least 12 characters.", file=sys.stderr)
        return 1

    if not configured_password:
        confirm = getpass.getpass("Confirm password: ")
        if password != confirm:
            print("Passwords do not match.", file=sys.stderr)
            return 1

    with app.app_context():
        if User.query.filter_by(email=email).first():
            print("An account with this email already exists.", file=sys.stderr)
            return 1
        admin = User(name=name, email=email, role="admin", status="active")
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        print(f"Administrator account created for {email}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
