import bcrypt
import time
import os

USER_FILE = "users.txt"
ATTEMPTS = {}

# ----------------------------
# Password Hashing (bcrypt)
# ----------------------------
def hash_password(password):
    salt = bcrypt.gensalt()  # includes cost factor
    return bcrypt.hashpw(password.encode(), salt)

def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed)


# ----------------------------
# Password Validation
# ----------------------------
def validate_password(password):
    if password == "":
        return False, "Password is required."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in "@#$%^&*!" for c in password)

    if not has_upper:
        return False, "Must include uppercase letter."
    if not has_lower:
        return False, "Must include lowercase letter."
    if not has_digit:
        return False, "Must include a number."
    if not has_special:
        return False, "Must include special character (@#$%^&*!)."

    return True, "Strong password"


# ----------------------------
# User Existence Check
# ----------------------------
def user_exists(username):
    if not os.path.exists(USER_FILE):
        return False

    with open(USER_FILE, "r") as f:
        for line in f:
            u = line.strip().split(":")[0]
            if u == username:
                return True
    return False


# ----------------------------
# Rate Limiting
# ----------------------------
def rate_limit(username):
    now = time.time()

    if username in ATTEMPTS:
        last_time = ATTEMPTS[username]
        if now - last_time < 3:  # 3 seconds delay
            return True

    ATTEMPTS[username] = now
    return False


# ----------------------------
# Register
# ----------------------------
def register(username, password):
    if username.strip() == "":
        return False, "Username required"

    if user_exists(username):
        return False, "Username already exists"

    valid, msg = validate_password(password)
    if not valid:
        return False, msg

    hashed = hash_password(password)

    with open(USER_FILE, "a") as f:
        f.write(f"{username}:{hashed.decode()}\n")

    return True, "User registered successfully"


# ----------------------------
# Login
# ----------------------------
def login(username, password):
    if rate_limit(username):
        return "Too many attempts. Try again later."

    if not os.path.exists(USER_FILE):
        return "No users registered"

    with open(USER_FILE, "r") as f:
        for line in f:
            try:
                u, h = line.strip().split(":")
            except ValueError:
                continue  # skip corrupted lines

            if u == username:
                if verify_password(password, h.encode()):
                    return "Login successful"
                else:
                    return "Invalid username or password"

    return "Invalid username or password"