import sqlite3
import hashlib
import os

DB_PATH = os.path.join("database", "users.db")

# -------------------------------
# PASSWORD HELPERS
# -------------------------------
def make_hash(password: str) -> str:
    """Hash a password using SHA-256."""
    return hashlib.sha256(str.encode(password)).hexdigest()

def check_hash(password: str, hashed: str) -> bool:
    """Verify a password against a hashed value."""
    return make_hash(password) == hashed

# -------------------------------
# USER MANAGEMENT
# -------------------------------
def create_user_table():
    """Create users and user_skills tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Users table
    c.execute('CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, password TEXT)')
    # Skills table
    c.execute('CREATE TABLE IF NOT EXISTS user_skills(username TEXT, skill TEXT)')
    conn.commit()
    conn.close()

def add_user(username: str, password: str):
    """Insert a new user into the database."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT INTO users(username, password) VALUES (?, ?)', 
              (username, make_hash(password)))
    conn.commit()
    conn.close()

def login_user(username: str, password: str):
    """Check login credentials."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE username=? AND password=?', 
              (username, make_hash(password)))
    data = c.fetchall()
    conn.close()
    return data

# -------------------------------
# SKILL MANAGEMENT
# -------------------------------
def save_user_skills(username: str, skills: list):
    """Replace old skills with new ones for the given user."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('DELETE FROM user_skills WHERE username=?', (username,))
    for skill in skills:
        c.execute('INSERT INTO user_skills(username, skill) VALUES (?, ?)', (username, skill))
    conn.commit()
    conn.close()

def get_user_skills(username: str):
    """Retrieve all saved skills for a user."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT skill FROM user_skills WHERE username=?', (username,))
    rows = c.fetchall()
    conn.close()
    return [row[0] for row in rows]
