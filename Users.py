import streamlit as st
import json
from pathlib import Path

# File path
BASE_DIR = Path(__file__).parent
USERS_FILE = BASE_DIR / "data" / "users.json"

# Initial users data
default_users = {
    "admin": {
        "password": "12345",
        "role": "admin",
        "email": "admin@example.com"
    },
    "user": {
        "password": "user123",
        "role": "user",
        "email": "user1@example.com"
    }
}

# Demo cards data - Keep this!
demo_cards = {
    "4111111111111111": {
        "name": "JOHN DOE",
        "exp_month": "12",
        "exp_year": "2025",
        "cvv": "123",
        "balance": 1000000
    },
    "5111111111111111": {
        "name": "JANE DOE",
        "exp_month": "06",
        "exp_year": "2024",
        "cvv": "456",
        "balance": 500000
    }
}

def init_users():
    """Initialize users data"""
    try:
        if USERS_FILE.exists():
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                loaded_users = json.load(f)
                # Ensure admin always exists
                if "admin" not in loaded_users:
                    loaded_users["admin"] = default_users["admin"]
                return loaded_users
        else:
            USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(USERS_FILE, 'w', encoding='utf-8') as f:
                json.dump(default_users, f, indent=4, ensure_ascii=False)
            return default_users
    except Exception as e:
        print(f"Error initializing users: {e}")  # Debug print
        return default_users

# Initialize global users variable
users = init_users()

def save_users():
    """Save users to JSON file"""
    try:
        USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving users: {e}")  # Debug print
        return False

def check_credentials(username, password):
    """Check if username and password are correct"""
    if username in users and users[username]['password'] == password:
        return True
    return False

def get_user_role(username):
    """Get user role"""
    return users.get(username, {}).get('role', None)

def is_admin(username):
    """Check if user is admin"""
    return get_user_role(username) == "admin"

def add_user(username, password, role="user", email=""):
    """Add new user"""
    if username not in users:
        users[username] = {
            "password": password,
            "role": role,
            "email": email
        }
        return save_users()
    return False
