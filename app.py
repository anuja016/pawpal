import os

from cs50 import SQL
import sqlite3
from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
import time
from werkzeug.utils import secure_filename

from helpers import apology, login_required

UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

# create folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# helper to check allowed file types
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# Configure application
app = Flask(__name__)

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///dogs.db")

@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show homepage"""
    user = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])
    photos = db.execute("SELECT photo FROM photos WHERE user_id = ? ORDER BY upload_time DESC;", session["user_id"])

    # If for some reason user not found
    if not user:
        return apology("User not found")

    user = user[0]

    return render_template("homepage.html", user=user, photos=photos)

@app.route("/edit", methods=["GET", "POST"])
@login_required
def edit():
    """Edit user info"""
    if request.method == "POST":
        field = request.form.get("field")
        updated = request.form.get("updated")
        file = request.files.get("profile_pic")

        if not field:
            return apology("Select Field")

        if field == "profile_pic":
            if not file or file.filename == "":
                return apology("Please upload new Profile Picture")
        else:
            if not updated:
                return apology("Please update selected field")

        # Handle profile picture update
        if field == "profile_pic" and file:
            # 1. Get old filename from DB
            old_pic = db.execute("SELECT profile_pic FROM users WHERE id = ?", session["user_id"])[0]["profile_pic"]

            # 2. Delete old file if it exists
            if old_pic:
                old_path = os.path.join(UPLOAD_FOLDER, old_pic)
                if os.path.exists(old_path):
                    os.remove(old_path)

            # 3. Save new file with unique name
            filename = secure_filename(file.filename)
            unique_filename = f"{int(time.time())}_{filename}"
            filepath = os.path.join(UPLOAD_FOLDER, unique_filename)
            file.save(filepath)

            # 4. Update database with new filename
            db.execute("UPDATE users SET profile_pic = ? WHERE id = ?;", unique_filename, session["user_id"])

        elif field == "password" and updated:
            db.execute("UPDATE users SET hash = ? WHERE id = ?;", generate_password_hash(updated), session["user_id"])

        elif field in ["username", "fullname", "dogname", "description"] and updated:
            db.execute(f"UPDATE users SET {field} = ? WHERE id = ?", updated, session["user_id"])

        return redirect("/")

    else:
        return render_template("edit.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username")

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password")

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password")

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """register the user"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")
        owner = request.form.get("fullname")
        dog_name = request.form.get("dogname")
        dog_breed = request.form.get("dogbreed")
        description = request.form.get("description")
        profile_picture = request.files.get("profile_pic")

        # Ensure username was submitted
        if not username:
            return apology("username left empty")
        if not password:
            return apology("password left empty")
        if not confirmation:
            return apology("confirmation left empty")
        if not owner:
            return apology("owner left empty")
        if not dog_name:
            return apology("dog name left empty")
        if not dog_breed:
            return apology("dog breed left empty")
        if not description:
            return apology("description left empty")
        if not profile_picture:
            return apology("profile picture Left Empty")

        if password != confirmation:
            return apology("password and confirmation do not match")

        # Check that uploaded file is allowed
        if not allowed_file(profile_picture.filename):
            return apology("File type not allowed. Please upload png, jpg, jpeg, or gif.")

        # Generate the password hash
        password_hash = generate_password_hash(password)

         # save picture
        filename = secure_filename(profile_picture.filename)
        unique_filename = f"{int(time.time())}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, unique_filename)
        profile_picture.save(filepath)

        # insert with filename
        try:
            user_id = db.execute(
                "INSERT INTO users (username, hash, fullname, dogname, dogbreed, description, profile_pic) VALUES (?, ?, ?, ?, ?, ?, ?)",
                username, password_hash, owner, dog_name, dog_breed, description, unique_filename
            )
        except sqlite3.IntegrityError:
            return apology("Username is already taken")

        # Remember which user has logged in
        session["user_id"] = user_id

        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("register.html")

@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")

@app.route("/explore")
@login_required
def explore():
    return render_template("explore.html")


@app.route("/search")
@login_required
def search():
    q = request.args.get("q")
    if q:
        users = db.execute(
            "SELECT id, username FROM users WHERE id != ? AND username LIKE ? LIMIT 8;",
            session["user_id"], "%" + q + "%"
        )
    else:
        users = []
    return jsonify(users)

@app.route("/profile/<int:id>")
@login_required
def profile(id):
    user = db.execute("SELECT * FROM users WHERE id = ?", id)
    photos = db.execute("SELECT photo FROM photos WHERE user_id = ? ORDER BY upload_time DESC;", id)
    if not user:
        return apology("User not found")
    return render_template("profile.html", user=user[0], photos=photos)

@app.route("/message/<int:receiver_id>")
@login_required
def message(receiver_id):
    user = db.execute("SELECT * FROM users WHERE id = ?", receiver_id)[0]
    return render_template("message.html", user=user)

@app.route("/message", methods=["POST"])
@login_required
def send_message():
    sender_id = session["user_id"]
    receiver_id = request.form.get("to")
    message = request.form.get("message")

    if not message:
        return apology("Message cannot be empty")

    db.execute(
        "INSERT INTO messages (sender_id, receiver_id, message) VALUES (?, ?, ?)",
        sender_id, receiver_id, message
    )

    return redirect(f"/profile/{receiver_id}")


@app.route("/mail")
@login_required
def record():
    user_id = session["user_id"]
    messages = db.execute("""
        SELECT
            messages.id,
            messages.message,
            messages.timestamp,
            messages.sender_id,
            messages.receiver_id,
            senders.username AS sender_username,
            receivers.username AS receiver_username
        FROM messages
        JOIN users AS senders ON messages.sender_id = senders.id
        JOIN users AS receivers ON messages.receiver_id = receivers.id
        WHERE messages.sender_id = ? OR messages.receiver_id = ?
        ORDER BY messages.timestamp DESC;
    """, user_id, user_id)

    return render_template("mail.html", messages=messages)

@app.route("/mail/<int:message_id>")
@login_required
def view_message(message_id):
    message = db.execute("""
        SELECT
            messages.message,
            messages.timestamp,
            senders.username AS sender_username,
            receivers.username AS receiver_username
        FROM messages
        JOIN users AS senders ON messages.sender_id = senders.id
        JOIN users AS receivers ON messages.receiver_id = receivers.id
        WHERE messages.id = ?;
    """, message_id)[0]

    if not message:
        return apology("Message not Found")

    return render_template("view_message.html", message=message)

@app.route("/add", methods=["POST", "GET"])
@login_required
def add_photo():
    if request.method == "POST":
        photo = request.files.get("photo")

        if not photo:
            return apology("Field Left Empty.")

        # Check whether the uploaded file is allowed.
        if not allowed_file(photo.filename):
            return apology("File type not allowed. Please upload png, jpg, jpeg or gif")

        # Save picture.
        filename = secure_filename(photo.filename)
        unique_filename = f"{int(time.time())}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, unique_filename)
        photo.save(filepath)

        # Insert into DB
        db.execute(
            "INSERT INTO photos (user_id, photo) VALUES (?, ?);",
            session["user_id"],
            unique_filename
        )

        return redirect("/")

    else:
        return render_template("add_photo.html")

@app.route("/delete")
@login_required
def render_delete_page():
    photos = db.execute("SELECT * FROM photos WHERE user_id = ?;", session["user_id"])
    return render_template("delete_photo.html", photos=photos)

@app.route("/delete/<int:photo_id>")
@login_required
def delete_photo(photo_id):
    db.execute("DELETE FROM photos WHERE id = ? AND user_id = ?;", photo_id, session["user_id"])
    return redirect("/")

