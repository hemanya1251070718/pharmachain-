# auth.py — Authentication Module for PharmaChain
# Handles user registration, login, and session validation
# Uses SQLite database for credential storage

import sqlite3
import hashlib
import os
import secrets

DB_FILE = "users.db"

# ── Database Setup ──────────────────────────────────────────────
def init_db():
    """
    Creates the users table if it doesn't exist.
    Called once on app startup.
    """
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            email       TEXT    NOT NULL UNIQUE,
            username    TEXT    NOT NULL,
            password    TEXT    NOT NULL,
            role        TEXT    NOT NULL,
            created_at  TEXT    DEFAULT (datetime('now'))
        )
    """)

    conn.commit()
    conn.close()
    print("✅ Auth database ready.")


# ── Password Hashing ────────────────────────────────────────────
def hash_password(password):
    """
    Hashes a password using SHA-256.
    In production you'd use bcrypt — SHA-256 is fine for college project.

    Input:  raw password string
    Output: hashed hex string
    """
    return hashlib.sha256(password.encode()).hexdigest()


# ── Register User ───────────────────────────────────────────────
def register_user(email, username, password, role):
    """
    Registers a new user in the database.

    Inputs:
    - email:    must be unique
    - username: display name
    - password: will be hashed before storing
    - role:     'MANUFACTURER', 'DISTRIBUTOR', or 'CUSTOMER'

    Output:
    - dict with success bool and message
    """
    valid_roles = ['MANUFACTURER', 'DISTRIBUTOR', 'CUSTOMER']
    if role.upper() not in valid_roles:
        return {"success": False, "message": f"Invalid role. Must be one of: {valid_roles}"}

    if not email or not username or not password:
        return {"success": False, "message": "All fields are required"}

    if len(password) < 6:
        return {"success": False, "message": "Password must be at least 6 characters"}

    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (email, username, password, role) VALUES (?, ?, ?, ?)",
            (email.lower().strip(), username.strip(), hash_password(password), role.upper())
        )

        conn.commit()
        conn.close()

        print(f"✅ User registered: {email} as {role}")
        return {"success": True, "message": f"Account created successfully as {role}"}

    except sqlite3.IntegrityError:
        return {"success": False, "message": "This email is already registered"}

    except Exception as e:
        return {"success": False, "message": str(e)}


# ── Login User ──────────────────────────────────────────────────
def login_user(email, password):
    """
    Verifies credentials and returns user info.

    Inputs:
    - email
    - password

    Output:
    - dict with success, role, username if valid
    - dict with success=False and message if invalid
    """
    if not email or not password:
        return {"success": False, "message": "Email and password are required"}

    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, username, role FROM users WHERE email = ? AND password = ?",
            (email.lower().strip(), hash_password(password))
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            user_id, username, role = user
            print(f"✅ Login success: {email} ({role})")
            return {
                "success":  True,
                "user_id":  user_id,
                "username": username,
                "role":     role,
                "message":  "Login successful"
            }
        else:
            return {"success": False, "message": "Invalid email or password"}

    except Exception as e:
        return {"success": False, "message": str(e)}


# ── Get User by ID ──────────────────────────────────────────────
def get_user_by_id(user_id):
    """
    Fetches user info by ID (used for session validation).

    Input:  user_id integer
    Output: dict with user info or None
    """
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, email, username, role FROM users WHERE id = ?",
            (user_id,)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            return {"id": user[0], "email": user[1], "username": user[2], "role": user[3]}
        return None

    except Exception as e:
        return None


# ── Quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()

    # Test registration
    print(register_user("mfr@test.com",  "SunPharma",  "pass123", "MANUFACTURER"))
    print(register_user("dist@test.com", "QuickShip",  "pass123", "DISTRIBUTOR"))
    print(register_user("cust@test.com", "Hemanya",    "pass123", "CUSTOMER"))

    # Test login
    print(login_user("mfr@test.com", "pass123"))
    print(login_user("mfr@test.com", "wrongpass"))

    # Test duplicate
    print(register_user("mfr@test.com", "Anyone", "pass456", "MANUFACTURER"))
