from flask import Flask, render_template, request, redirect, session
import sqlite3
import bcrypt
import os
from datetime import datetime
import pyautogui
import time

app = Flask(__name__)
app.secret_key = "securelogin123"

os.makedirs("database", exist_ok=True)
os.makedirs("Output", exist_ok=True)
os.makedirs("Screenshots", exist_ok=True)

conn = sqlite3.connect("database/users.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password BLOB
)
""")

conn.commit()
conn.close()


def save_history(username, action):
    with open("Output/login_history.txt", "a") as f:
        f.write(f"{datetime.now()} | {username} | {action}\n")


def save_screenshot(name):
    time.sleep(2)
    filename = "Screenshots/" + name + "_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".png"
    pyautogui.screenshot().save(filename)


@app.route("/")
def login_page():
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"].strip()

        if username == "" or password == "":
            return "All fields are required."

        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

        conn = sqlite3.connect("database/users.db")
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users(username,password) VALUES(?,?)",
                (username, hashed)
            )
            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "Username already exists."

        conn.close()

        save_history(username, "Registered")
        save_screenshot("Register")

        return redirect("/")

    return render_template("register.html")
# ---------------- LOGIN ----------------

@app.route("/login", methods=["POST"])
def login():

    username = request.form["username"].strip()
    password = request.form["password"].strip()

    conn = sqlite3.connect("database/users.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT password FROM users WHERE username=?",
        (username,)
    )

    user = cursor.fetchone()

    conn.close()

    if user is None:
        return "Invalid Username!"

    stored_password = user[0]

    if bcrypt.checkpw(password.encode(), stored_password):

        session["username"] = username

        save_history(username, "Login")

        save_screenshot("Login")

        return redirect("/home")

    else:

        return "Invalid Password!"


# ---------------- HOME ----------------

@app.route("/home")
def home():

    if "username" not in session:
        return redirect("/")

    # Wait for the page to load
    time.sleep(2)

    # Save screenshot automatically
    save_screenshot("Home")

    return render_template(
        "home.html",
        username=session["username"]
    )


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    if "username" in session:

        save_history(session["username"], "Logout")

        save_screenshot("Logout")

        session.clear()

    return redirect("/")


# ---------------- RUN APP ----------------

if __name__ == "__main__":

    app.run(debug=True)