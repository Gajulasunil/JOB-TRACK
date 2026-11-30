import os
from functools import wraps
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key-before-deployment")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "jobtrack"),
    "port": int(os.getenv("DB_PORT", "3306")),
}

STATUSES = ["Saved", "Applied", "Interview", "Offer", "Rejected"]


def get_db():
    return mysql.connector.connect(**DB_CONFIG)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def fetch_one(query, params=()):
    conn = get_db()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(query, params)
        return cur.fetchone()
    finally:
        cur.close()
        conn.close()


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email, and a password of at least 8 characters.", "danger")
            return render_template("register.html")
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                (name, email, generate_password_hash(password))
            )
            conn.commit()
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
        except Error as exc:
            conn.rollback()
            if getattr(exc, "errno", None) == 1062:
                flash("That email address is already registered.", "danger")
            else:
                app.logger.exception("Registration failed")
                flash("Could not create your account. Check your database setup.", "danger")
        finally:
            cur.close()
            conn.close()
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = fetch_one("SELECT id, name, email, password_hash FROM users WHERE email=%s", (email,))
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    search = request.args.get("q", "").strip()
    status = request.args.get("status", "").strip()
    conn = get_db()
    try:
        cur = conn.cursor(dictionary=True)
        base = "SELECT * FROM applications WHERE user_id=%s"
        params = [session["user_id"]]
        if search:
            base += " AND (company LIKE %s OR role LIKE %s OR location LIKE %s)"
            like = f"%{search}%"
            params.extend([like, like, like])
        if status in STATUSES:
            base += " AND status=%s"
            params.append(status)
        base += " ORDER BY created_at DESC"
        cur.execute(base, tuple(params))
        applications = cur.fetchall()

        cur.execute("""
            SELECT
              COUNT(*) AS total,
              SUM(status='Applied') AS applied,
              SUM(status='Interview') AS interviews,
              SUM(status='Offer') AS offers,
              SUM(status='Rejected') AS rejected
            FROM applications WHERE user_id=%s
        """, (session["user_id"],))
        stats = cur.fetchone()
        return render_template("dashboard.html", applications=applications, stats=stats,
                               search=search, selected_status=status, statuses=STATUSES)
    finally:
        cur.close()
        conn.close()


@app.route("/applications/new", methods=["GET", "POST"])
@login_required
def new_application():
    if request.method == "POST":
        data = application_form_data()
        if not data["company"] or not data["role"]:
            flash("Company and job role are required.", "danger")
            return render_template("application_form.html", application=data, statuses=STATUSES, page_title="Add application")
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO applications
                (user_id, company, role, location, job_type, job_url, status, applied_date, interview_date, notes)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (session["user_id"], data["company"], data["role"], data["location"],
                  data["job_type"], data["job_url"], data["status"], data["applied_date"] or None,
                  data["interview_date"] or None, data["notes"]))
            conn.commit()
            flash("Job application added successfully.", "success")
            return redirect(url_for("dashboard"))
        finally:
            cur.close()
            conn.close()
    return render_template("application_form.html", application={}, statuses=STATUSES, page_title="Add application")


@app.route("/applications/<int:app_id>/edit", methods=["GET", "POST"])
@login_required
def edit_application(app_id):
    application = fetch_one("SELECT * FROM applications WHERE id=%s AND user_id=%s",
                            (app_id, session["user_id"]))
    if not application:
        abort(404)
    if request.method == "POST":
        data = application_form_data()
        if not data["company"] or not data["role"]:
            flash("Company and job role are required.", "danger")
            return render_template("application_form.html", application=data, statuses=STATUSES, page_title="Edit application")
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute("""
                UPDATE applications SET company=%s, role=%s, location=%s, job_type=%s,
                job_url=%s, status=%s, applied_date=%s, interview_date=%s, notes=%s
                WHERE id=%s AND user_id=%s
            """, (data["company"], data["role"], data["location"], data["job_type"], data["job_url"],
                  data["status"], data["applied_date"] or None, data["interview_date"] or None,
                  data["notes"], app_id, session["user_id"]))
            conn.commit()
            flash("Application updated.", "success")
            return redirect(url_for("dashboard"))
        finally:
            cur.close()
            conn.close()
    return render_template("application_form.html", application=application, statuses=STATUSES, page_title="Edit application")


@app.route("/applications/<int:app_id>")
@login_required
def application_detail(app_id):
    application = fetch_one("SELECT * FROM applications WHERE id=%s AND user_id=%s",
                            (app_id, session["user_id"]))
    if not application:
        abort(404)
    return render_template("detail.html", application=application)


@app.route("/applications/<int:app_id>/delete", methods=["POST"])
@login_required
def delete_application(app_id):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM applications WHERE id=%s AND user_id=%s",
                    (app_id, session["user_id"]))
        conn.commit()
        if cur.rowcount:
            flash("Application deleted.", "success")
        else:
            flash("Application not found.", "warning")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("dashboard"))


def application_form_data():
    return {
        "company": request.form.get("company", "").strip(),
        "role": request.form.get("role", "").strip(),
        "location": request.form.get("location", "").strip(),
        "job_type": request.form.get("job_type", "Full-time"),
        "job_url": request.form.get("job_url", "").strip(),
        "status": request.form.get("status", "Saved") if request.form.get("status") in STATUSES else "Saved",
        "applied_date": request.form.get("applied_date", ""),
        "interview_date": request.form.get("interview_date", ""),
        "notes": request.form.get("notes", "").strip(),
    }


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
