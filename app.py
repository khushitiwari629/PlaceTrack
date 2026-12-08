from flask import Flask, render_template, request, redirect, url_for, flash, Response
import csv
import io
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "placetrack_secret_key_123"

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# Connect to database
def get_db_connection():
    conn = sqlite3.connect("placements.db")
    conn.row_factory = sqlite3.Row
    return conn

    # User Account Model
class User(UserMixin):

    def __init__(self, id, username, email, password):
        self.id = id
        self.username = username
        self.email = email
        self.password = password


# Load logged-in user
@login_manager.user_loader
def load_user(user_id):
    
    conn = get_db_connection()

    user = conn.execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    conn.close()

    if user:
        return User(
            user["id"],
            user["username"],
            user["email"],
            user["password"]
        )

    return None
# Create database table
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT NOT NULL,
            applied_date TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)
        # Add user_id column to applications table
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(applications)").fetchall()
    ]

    if "user_id" not in columns:
        conn.execute("""
            ALTER TABLE applications
            ADD COLUMN user_id INTEGER REFERENCES users(id)
        """)
    conn.commit()
    conn.close()

# Home page




@app.route("/")
@login_required
def home():
    search = request.args.get("search", "")
    status_filter = request.args.get("status", "")
    sort_order = request.args.get("sort", "newest")
    start_date = request.args.get("start_date", "")
    end_date = request.args.get("end_date", "")

    conn = get_db_connection()

    # Get dashboard statistics
    stats = conn.execute("""
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN status = 'Selected' THEN 1 ELSE 0 END) AS selected,
            SUM(CASE WHEN status = 'Interview' THEN 1 ELSE 0 END) AS interview,
            SUM(CASE WHEN status = 'Rejected' THEN 1 ELSE 0 END) AS rejected,
            SUM(CASE WHEN status = 'Shortlisted' THEN 1 ELSE 0 END) AS shortlisted
        FROM applications
        WHERE user_id = ?
    """, (current_user.id,)).fetchone()

    # Search and filter applications
    query = """
        SELECT * FROM applications
        WHERE user_id = ?
    """
    params = [current_user.id]

    if search:
        query += " AND company LIKE ?"
        params.append("%" + search + "%")

    if status_filter:
        query += " AND status = ?"
        params.append(status_filter)

    if start_date:
        query += " AND applied_date >= ?"
        params.append(start_date)

    if end_date:
        query += " AND applied_date <= ?"
        params.append(end_date)

    if sort_order == "oldest":
        query += " ORDER BY applied_date ASC"
    else:
        query += " ORDER BY applied_date DESC"

    applications = conn.execute(query, params).fetchall()
    conn.close()

    success_rate = 0

    if stats["total"] > 0:
        success_rate = round(
            (stats["selected"] / stats["total"]) * 100, 2
        )

    return render_template(
        "index.html",
        applications=applications,
        total=stats["total"],
        stats=stats,
        search=search,
        status_filter=status_filter,
        sort_order=sort_order,
        start_date=start_date,
        end_date=end_date,
        success_rate=success_rate
    )

# Add application
@app.route("/add", methods=["POST"])
@login_required
def add_application():

    company = request.form["company"]
    role = request.form["role"]
    status = request.form["status"]
    applied_date = request.form["applied_date"]

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO applications
        (company, role, status, applied_date , user_id)
        VALUES (?, ?, ?, ?, ?)
    """, (company, role, status, applied_date, current_user.id))

    conn.commit()
    conn.close()

    return redirect("/")
# Delete application
@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete_application(id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM applications WHERE id = ? AND user_id = ?",
        (id, current_user.id)
    )

    conn.commit()
    conn.close()

    return redirect("/")

# Edit application
@app.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_application(id):

    conn = get_db_connection()

    application = conn.execute(
    "SELECT * FROM applications WHERE id = ? AND user_id = ?",
    (id, current_user.id)
).fetchone()

    if application is None:
        conn.close()
        return "Application not found", 404

    if request.method == "POST":

        company = request.form["company"]
        role = request.form["role"]
        status = request.form["status"]
        applied_date = request.form["applied_date"]

        conn.execute("""
            UPDATE applications
            SET company = ?, role = ?, status = ?, applied_date = ?
            WHERE id = ? AND user_id = ?
        """, (company, role, status, applied_date, id , current_user.id))

        conn.commit()
        conn.close()

        return redirect("/")

    conn.close()

    return render_template(
        "edit.html",
        application=application
    )

# User Registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO users (username, email, password)
                VALUES (?, ?, ?)
            """, (username, email, hashed_password))

            conn.commit()
            flash("Registration successful! Please login.")

            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("Username or email already exists.")

        finally:
            conn.close()

    return render_template("register.html")
# User Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()

        user_data = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        conn.close()

        if user_data and check_password_hash(
            user_data["password"], password
        ):
            user = User(
                user_data["id"],
                user_data["username"],
                user_data["email"],
                user_data["password"]
            )

            login_user(user)
            return redirect(url_for("home"))

        flash("Invalid username or password.")

    return render_template("login.html")
# User Logout
@app.route("/logout")
@login_required
def logout():

    logout_user()

    flash("You have been logged out.")

    return redirect(url_for("login"))

@app.route("/export")
@login_required
def export_applications():

    conn = get_db_connection()

    applications = conn.execute("""
        SELECT company, role, status, applied_date
        FROM applications
        WHERE user_id = ?
        ORDER BY id DESC
    """, (current_user.id,)).fetchall()

    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["Company", "Job Role", "Status", "Application Date"])

    for app in applications:
        writer.writerow([
            app["company"],
            app["role"],
            app["status"],
            app["applied_date"]
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=PlaceTrack_Applications.csv"
        }
    )


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
