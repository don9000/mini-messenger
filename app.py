from flask import Flask, render_template, request, redirect
import sqlite3
import os

app = Flask(__name__)

# Database path inside the container (will map to Docker volume)
DB_DIR = "/app/data"
DB_PATH = os.path.join(DB_DIR, "messages.db")

# Make sure the data directory exists
os.makedirs(DB_DIR, exist_ok=True)

# Initialize database if it doesn't exist
def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT
            )
        """)
init_db()

@app.route("/")
def index():
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute("SELECT text FROM messages").fetchall()
    messages = [r[0] for r in rows]
    return render_template("index.html", messages=messages)

@app.route("/add", methods=["POST"])
def add_message():
    text = request.form.get("message")
    if text:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("INSERT INTO messages (text) VALUES (?)", (text,))
            conn.commit()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
