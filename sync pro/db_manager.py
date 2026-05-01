import sqlite3
import hashlib
from datetime import datetime

# --- 🔐 HASH FUNCTION ---
def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()


# --- 🗄️ DATABASE INIT ---
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()

    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT
        )
    ''')

    # History table (FIXED)
    c.execute('''
        CREATE TABLE IF NOT EXISTS history (
            username TEXT,
            score REAL,
            date TEXT
        )
    ''')

    conn.commit()
    conn.close()


# --- 👤 REGISTER USER ---
def add_user(username, password):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()

    try:
        c.execute(
            'INSERT INTO users(username, password) VALUES (?, ?)',
            (username, make_hashes(password))
        )
        conn.commit()
        return True

    except Exception as e:
        print("Register Error:", e)   # debug ke liye
        return False

    finally:
        conn.close()


# --- 🔑 LOGIN USER ---
def login_user(username, password):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()

    c.execute(
        'SELECT * FROM users WHERE username=? AND password=?',
        (username, make_hashes(password))
    )

    data = c.fetchone()   # ✅ important change

    conn.close()

    return data is not None   # ✅ True/False return


# --- 📊 ADD HISTORY ---
def add_history(username, score):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()

    date = datetime.now().strftime("%Y-%m-%d %H:%M")

    c.execute(
        'INSERT INTO history(username, score, date) VALUES (?, ?, ?)',
        (username, score, date)
    )

    conn.commit()
    conn.close()


# --- 📈 GET HISTORY ---
def get_history(username):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()

    c.execute(
        'SELECT score, date FROM history WHERE username=? ORDER BY date ASC',
        (username,)
    )

    data = c.fetchall()

    conn.close()

    return data