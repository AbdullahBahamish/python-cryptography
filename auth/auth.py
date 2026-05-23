"""bcrypt-backed authentication helpers."""

from __future__ import annotations

import time
from pathlib import Path

import bcrypt

APP_DIR = Path(__file__).resolve().parent.parent / ".local_data"
USER_FILE = APP_DIR / "users.txt"
ATTEMPTS: dict[str, float] = {}


def hash_password(password: str) -> bytes:
    """Hash a plaintext password with bcrypt."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())


def verify_password(password: str, hashed: bytes) -> bool:
    """Verify a plaintext password against a bcrypt hash."""
    return bcrypt.checkpw(password.encode(), hashed)


def validate_password(password: str) -> tuple[bool, str]:
    """Apply the registration password policy."""
    if password == "":
        return False, "Password is required."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if not any(char.isupper() for char in password):
        return False, "Must include uppercase letter."
    if not any(char.islower() for char in password):
        return False, "Must include lowercase letter."
    if not any(char.isdigit() for char in password):
        return False, "Must include a number."
    if not any(char in "@#$%^&*!" for char in password):
        return False, "Must include special character (@#$%^&*!)."
    return True, "Strong password"


def user_exists(username: str) -> bool:
    """Check whether a username already exists."""
    if not USER_FILE.exists():
        return False

    for line in USER_FILE.read_text(encoding="utf-8").splitlines():
        user = line.strip().split(":", maxsplit=1)[0]
        if user == username:
            return True
    return False


def rate_limit(username: str) -> bool:
    """Enforce a short delay between repeated login attempts per username."""
    now = time.time()
    last_attempt = ATTEMPTS.get(username)
    if last_attempt is not None and now - last_attempt < 3:
        return True
    ATTEMPTS[username] = now
    return False


def register(username: str, password: str) -> tuple[bool, str]:
    """Register a new user."""
    if username.strip() == "":
        return False, "Username required"
    if any(char in username for char in ":\n\r"):
        return False, "Username contains invalid characters"
    if user_exists(username):
        return False, "Username already exists"

    valid, message = validate_password(password)
    if not valid:
        return False, message

    APP_DIR.mkdir(parents=True, exist_ok=True)
    with USER_FILE.open("a", encoding="utf-8") as handle:
        handle.write(f"{username}:{hash_password(password).decode()}\n")
    return True, "User registered successfully"


def login(username: str, password: str) -> str:
    """Authenticate a user against stored bcrypt hashes."""
    if rate_limit(username):
        return "Too many attempts. Try again later."
    if not USER_FILE.exists():
        return "No users registered"

    with USER_FILE.open("r", encoding="utf-8") as handle:
        for line in handle:
            try:
                user, hashed = line.strip().split(":", maxsplit=1)
            except ValueError:
                continue

            if user == username:
                if verify_password(password, hashed.encode()):
                    return "Login successful"
                return "Invalid username or password"

    return "Invalid username or password"

