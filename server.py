from flask import Flask, render_template, request, redirect, session
from flask_socketio import SocketIO, emit
import sqlite3

app = Flask(__name__)
app.secret_key = "secretkey"
socketio = SocketIO(app)

# -------------------------
# USERS (LOGIN)
# -------------------------
users = {
    "admin": "admin123",
    "student": "1234"
}

# -------------------------
# DATABASE SETUP
# -------------------------
def init_db():
    conn = sqlite3.connect("parking.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS parking (
        zone TEXT,
        slot TEXT,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()

def load_data():
    conn = sqlite3.connect("parking.db")
    c = conn.cursor()

    c.execute("SELECT * FROM parking")
    rows = c.fetchall()

    data = {}
    for zone, slot, status in rows:
        if zone not in data:
            data[zone] = {}
        data[zone][slot] = status

    conn.close()
    return data

def update_db(zone, slot, status):
    conn = sqlite3.connect("parking.db")
    c = conn.cursor()

    c.execute("UPDATE parking SET status=? WHERE zone=? AND slot=?",
              (status, zone, slot))

    conn.commit()
    conn.close()

def seed_data():
    conn = sqlite3.connect("parking.db")
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM parking")
    count = c.fetchone()[0]

    if count == 0:
        zones = {
            "Zone A": ["A1", "A2"],
            "Zone B": ["B1", "B2"],
            "Zone C": ["C1", "C2"]
        }

        for zone, slots in zones.items():
            for slot in slots:
                c.execute("INSERT INTO parking VALUES (?, ?, ?)",
                          (zone, slot, "free"))

    conn.commit()
    conn.close()

# Initialize DB
init_db()
seed_data()

# Load into memory
parking_slots = load_data()

# -------------------------
# ROUTES
# -------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username in users and users[username] == password:
            session["user"] = username
            return redirect("/")
        else:
            return "Invalid credentials"

    return render_template("login.html")

@app.route("/")
def index():
    if "user" not in session:
        return redirect("/login")

    return render_template("index.html", user=session["user"])

# -------------------------
# WEBSOCKET EVENTS
# -------------------------
@socketio.on("connect")
def handle_connect():
    emit("update", parking_slots)

@socketio.on("update_slot")
def handle_update(data):
    zone = data["zone"]
    slot = data["slot"]
    status = data["status"]

    parking_slots[zone][slot] = status
    update_db(zone, slot, status)

    emit("update", parking_slots, broadcast=True)

@socketio.on("disconnect")
def handle_disconnect():
    print("Client disconnected")

# -------------------------
# RUN
# -------------------------
if __name__ == "__main__":
    socketio.run(app, debug=True)
