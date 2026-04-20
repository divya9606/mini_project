"""
Token Request Management System - Flask Backend
Features: Token requests, approval, cancellation, position 2 alerts, real-time queue
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import hashlib
from functools import wraps

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

app = Flask(__name__)
app.secret_key = "token_system_secret_key_2024"

DB_PATH = "token_system.db"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = hashlib.sha256("admin123".encode()).hexdigest()
AVG_SERVICE_TIME = 5  # average minutes per token

# ═══════════════════════════════════════════════════════════
# 📧 GMAIL EMAIL CONFIGURATION  — 100% FREE FOREVER
# ═══════════════════════════════════════════════════════════
# Step 1: Use any Gmail account (create a new one if you want)
# Step 2: Enable 2-Step Verification on that Gmail account
#         → myaccount.google.com → Security → 2-Step Verification
# Step 3: Create an App Password:
#         → myaccount.google.com → Security → App Passwords
#         → Select "Mail" and "Windows Computer" → Generate
#         → Copy the 16-character password shown
# Step 4: Paste your Gmail and that App Password below
# ═══════════════════════════════════════════════════════════
GMAIL_ADDRESS   = "divyakamesh90@gmail.com"
GMAIL_APP_PASS  = "rjqd yhiw dthz xbre"    # ← 16-char App Password (with spaces is fine)
OFFICE_NAME     = "TokenFlow Office"       # ← shown in all emails
EMAIL_ENABLED   = GMAIL_ADDRESS != "your_gmail@gmail.com"  # auto-detects if configured


def send_email(to_address, subject, html_body):
    """
    Send a styled HTML email via Gmail SMTP.
    Returns (success: bool, message: str)
    """
    if not EMAIL_ENABLED:
        print(f"[EMAIL SKIPPED] Gmail not configured. Would send to: {to_address} | {subject}")
        return False, "Email not configured"

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = f"{OFFICE_NAME} <{GMAIL_ADDRESS}>"
        msg["To"]      = to_address

        # Attach HTML version
        msg.attach(MIMEText(html_body, "html"))

        # Connect to Gmail SMTP and send
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASS.replace(" ", ""))
            server.sendmail(GMAIL_ADDRESS, to_address, msg.as_string())

        print(f"[EMAIL SENT] To: {to_address} | Subject: {subject}")
        return True, "Sent"

    except smtplib.SMTPAuthenticationError:
        print("[EMAIL ERROR] Gmail authentication failed. Check your App Password.")
        return False, "Auth failed — check App Password"
    except Exception as e:
        print(f"[EMAIL ERROR] {e}")
        return False, str(e)


def email_next_turn(name, email, token_number, service_type):
    """Email sent when someone becomes next in queue (position 1)."""
    subject = f"🔔 Your Turn is Next — {OFFICE_NAME}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:520px;margin:auto;background:#f9f9f9;border-radius:12px;overflow:hidden;border:1px solid #e0e0e0">
      <div style="background:#0d1b2a;padding:28px 32px;text-align:center">
        <h1 style="color:#00c9a7;margin:0;font-size:26px;letter-spacing:1px">◈ TokenFlow</h1>
        <p style="color:#94a3b8;margin:6px 0 0;font-size:13px">{OFFICE_NAME}</p>
      </div>
      <div style="padding:32px">
        <div style="background:#fff3cd;border:1px solid #ffc107;border-radius:8px;padding:16px 20px;margin-bottom:24px;text-align:center">
          <span style="font-size:2rem">🔔</span>
          <h2 style="color:#856404;margin:8px 0 4px;font-size:20px">Your Turn is NEXT!</h2>
          <p style="color:#856404;margin:0;font-size:14px">Please come to the counter immediately</p>
        </div>
        <p style="color:#333;font-size:15px">Hello <strong>{name}</strong>,</p>
        <p style="color:#555;font-size:14px;line-height:1.7">
          The person before you is currently being served. <strong>You are next!</strong>
          Please make your way to the service counter now so we can serve you without delay.
        </p>
        <div style="background:#f0faf8;border:1px solid #00c9a7;border-radius:8px;padding:16px 20px;margin:20px 0">
          <table style="width:100%;font-size:14px;color:#333">
            <tr><td style="padding:4px 0;color:#666">Token Number</td>
                <td style="font-weight:700;color:#00c9a7;font-family:monospace;font-size:18px">{token_number}</td></tr>
            <tr><td style="padding:4px 0;color:#666">Service</td>
                <td style="font-weight:600">{service_type}</td></tr>
            <tr><td style="padding:4px 0;color:#666">Status</td>
                <td><span style="background:#00c9a7;color:#fff;padding:2px 10px;border-radius:20px;font-size:12px">NEXT IN QUEUE</span></td></tr>
          </table>
        </div>
        <p style="color:#888;font-size:12px;margin-top:24px;border-top:1px solid #eee;padding-top:16px">
          This is an automated message from {OFFICE_NAME}. Please do not reply to this email.
        </p>
      </div>
    </div>
    """
    return send_email(email, subject, html)


def email_token_approved(name, email, token_number, service_type, position):
    """Email sent when admin approves a token request."""
    subject = f"✅ Token Approved — {token_number} | {OFFICE_NAME}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:520px;margin:auto;background:#f9f9f9;border-radius:12px;overflow:hidden;border:1px solid #e0e0e0">
      <div style="background:#0d1b2a;padding:28px 32px;text-align:center">
        <h1 style="color:#00c9a7;margin:0;font-size:26px;letter-spacing:1px">◈ TokenFlow</h1>
        <p style="color:#94a3b8;margin:6px 0 0;font-size:13px">{OFFICE_NAME}</p>
      </div>
      <div style="padding:32px">
        <div style="background:#d4edda;border:1px solid #28a745;border-radius:8px;padding:16px 20px;margin-bottom:24px;text-align:center">
          <span style="font-size:2rem">✅</span>
          <h2 style="color:#155724;margin:8px 0 4px;font-size:20px">Token Approved!</h2>
          <p style="color:#155724;margin:0;font-size:14px">Your request has been accepted</p>
        </div>
        <p style="color:#333;font-size:15px">Hello <strong>{name}</strong>,</p>
        <p style="color:#555;font-size:14px;line-height:1.7">
          Your token request has been <strong>approved</strong>. You are now in the queue.
          You will receive another email when it is your turn.
        </p>
        <div style="background:#f0faf8;border:1px solid #00c9a7;border-radius:8px;padding:16px 20px;margin:20px 0">
          <table style="width:100%;font-size:14px;color:#333">
            <tr><td style="padding:4px 0;color:#666">Token Number</td>
                <td style="font-weight:700;color:#00c9a7;font-family:monospace;font-size:18px">{token_number}</td></tr>
            <tr><td style="padding:4px 0;color:#666">Service</td>
                <td style="font-weight:600">{service_type}</td></tr>
            <tr><td style="padding:4px 0;color:#666">Queue Position</td>
                <td style="font-weight:700;color:#4a9eff">#{position}</td></tr>
            <tr><td style="padding:4px 0;color:#666">Est. Wait Time</td>
                <td>{position * AVG_SERVICE_TIME} minutes</td></tr>
          </table>
        </div>
        <p style="color:#555;font-size:13px">
          💡 <strong>Tip:</strong> You can track your queue position live at the office display board.
        </p>
        <p style="color:#888;font-size:12px;margin-top:24px;border-top:1px solid #eee;padding-top:16px">
          This is an automated message from {OFFICE_NAME}. Please do not reply to this email.
        </p>
      </div>
    </div>
    """
    return send_email(email, subject, html)


def email_token_rejected(name, email, service_type):
    """Email sent when admin rejects a token request."""
    subject = f"❌ Token Request Update — {OFFICE_NAME}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:520px;margin:auto;background:#f9f9f9;border-radius:12px;overflow:hidden;border:1px solid #e0e0e0">
      <div style="background:#0d1b2a;padding:28px 32px;text-align:center">
        <h1 style="color:#00c9a7;margin:0;font-size:26px;letter-spacing:1px">◈ TokenFlow</h1>
        <p style="color:#94a3b8;margin:6px 0 0;font-size:13px">{OFFICE_NAME}</p>
      </div>
      <div style="padding:32px">
        <p style="color:#333;font-size:15px">Hello <strong>{name}</strong>,</p>
        <p style="color:#555;font-size:14px;line-height:1.7">
          Unfortunately your token request for <strong>{service_type}</strong> could not be processed at this time.
          Please visit the office or submit a new request.
        </p>
        <p style="color:#888;font-size:12px;margin-top:24px;border-top:1px solid #eee;padding-top:16px">
          This is an automated message from {OFFICE_NAME}. Please do not reply to this email.
        </p>
      </div>
    </div>
    """
    return send_email(email, subject, html)


# ─────────────────────────────────────────────
# DATABASE HELPERS
# ─────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # status: Pending / Approved / Rejected / Cancelled
    c.execute("""
        CREATE TABLE IF NOT EXISTS token_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            service_type TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # status: Waiting / Called / Completed / Cancelled
    c.execute("""
        CREATE TABLE IF NOT EXISTS queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token_number TEXT UNIQUE NOT NULL,
            request_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            status TEXT DEFAULT 'Waiting',
            position INTEGER,
            cancelled_at TIMESTAMP,
            called_at TIMESTAMP,
            completed_at TIMESTAMP,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (request_id) REFERENCES token_requests(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    c.execute("SELECT id FROM admin WHERE username = ?", (ADMIN_USERNAME,))
    if not c.fetchone():
        c.execute("INSERT INTO admin (username, password) VALUES (?, ?)",
                  (ADMIN_USERNAME, ADMIN_PASSWORD))

    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
# DECORATORS
# ─────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "admin" not in session:
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated


# ─────────────────────────────────────────────
# UTILITY FUNCTIONS
# ─────────────────────────────────────────────

def generate_token_number():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) as cnt FROM queue")
    row = c.fetchone()
    conn.close()
    num = (row["cnt"] or 0) + 1
    return f"T{num:03d}"


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def reorder_queue():
    """Recalculate positions for all Waiting tokens after cancel/call."""
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id FROM queue WHERE status = 'Waiting' ORDER BY position ASC")
    rows = c.fetchall()
    for new_pos, row in enumerate(rows, start=1):
        c.execute("UPDATE queue SET position = ? WHERE id = ?", (new_pos, row["id"]))
    conn.commit()
    conn.close()


def get_queue_stats():
    """Return full queue statistics."""
    conn = get_db()
    c = conn.cursor()

    # Now serving
    c.execute("""
        SELECT q.token_number, u.name, u.phone, tr.service_type
        FROM queue q
        JOIN users u ON q.user_id = u.id
        JOIN token_requests tr ON q.request_id = tr.id
        WHERE q.status = 'Called'
        ORDER BY q.called_at DESC LIMIT 1
    """)
    now_serving = c.fetchone()

    # Waiting tokens
    c.execute("""
        SELECT q.id, q.token_number, q.position, q.status,
               u.name, u.phone, tr.service_type, q.added_at
        FROM queue q
        JOIN users u ON q.user_id = u.id
        JOIN token_requests tr ON q.request_id = tr.id
        WHERE q.status = 'Waiting'
        ORDER BY q.position ASC
    """)
    waiting = c.fetchall()

    # Cancelled tokens today (shown in queue for visibility)
    c.execute("""
        SELECT q.id, q.token_number, q.position, q.status,
               u.name, u.phone, tr.service_type, q.cancelled_at
        FROM queue q
        JOIN users u ON q.user_id = u.id
        JOIN token_requests tr ON q.request_id = tr.id
        WHERE q.status = 'Cancelled'
        AND DATE(q.added_at) = DATE('now')
        ORDER BY q.cancelled_at DESC
    """)
    cancelled = c.fetchall()

    next_token = waiting[0] if waiting else None
    total_waiting = len(waiting)

    c.execute("SELECT COUNT(*) as cnt FROM queue WHERE status='Completed' AND DATE(completed_at)=DATE('now')")
    completed_today = c.fetchone()["cnt"]

    c.execute("SELECT COUNT(*) as cnt FROM queue WHERE status='Cancelled' AND DATE(cancelled_at)=DATE('now')")
    cancelled_today = c.fetchone()["cnt"]

    conn.close()

    return {
        "now_serving": dict(now_serving) if now_serving else None,
        "next_token": dict(next_token) if next_token else None,
        "waiting": [dict(w) for w in waiting],
        "cancelled": [dict(x) for x in cancelled],
        "total_waiting": total_waiting,
        "completed_today": completed_today,
        "cancelled_today": cancelled_today,
        "avg_wait": total_waiting * AVG_SERVICE_TIME
    }


# ─────────────────────────────────────────────
# PUBLIC ROUTES
# ─────────────────────────────────────────────

@app.route("/")
def index():
    stats = get_queue_stats()
    return render_template("index.html", stats=stats)


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        name     = request.form.get("name", "").strip()
        email    = request.form.get("email", "").strip()
        phone    = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm_password", "")

        if not all([name, email, phone, password]):
            error = "All fields are required."
        elif password != confirm:
            error = "Passwords do not match."
        elif len(password) < 6:
            error = "Password must be at least 6 characters."
        else:
            conn = get_db()
            c = conn.cursor()
            try:
                c.execute("INSERT INTO users (name, email, phone, password) VALUES (?, ?, ?, ?)",
                          (name, email, phone, hash_password(password)))
                conn.commit()
                conn.close()
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                conn.close()
                error = "Email already registered."

    return render_template("register.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email    = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email = ? AND password = ?",
                  (email, hash_password(password)))
        user = c.fetchone()
        conn.close()
        if user:
            session["user_id"]    = user["id"]
            session["user_name"]  = user["name"]
            session["user_phone"] = user["phone"]
            return redirect(url_for("user_dashboard"))
        else:
            error = "Invalid email or password."
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# ─────────────────────────────────────────────
# USER ROUTES
# ─────────────────────────────────────────────

@app.route("/dashboard")
@login_required
def user_dashboard():
    user_id = session["user_id"]
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        SELECT tr.id, tr.service_type, tr.description, tr.status,
               tr.created_at, tr.updated_at,
               q.token_number, q.position, q.status as queue_status,
               q.cancelled_at
        FROM token_requests tr
        LEFT JOIN queue q ON q.request_id = tr.id
        WHERE tr.user_id = ?
        ORDER BY tr.created_at DESC
    """, (user_id,))
    requests_list = [dict(r) for r in c.fetchall()]

    c.execute("SELECT COUNT(*) as cnt FROM token_requests WHERE user_id=? AND status='Pending'", (user_id,))
    pending_count = c.fetchone()["cnt"]
    c.execute("SELECT COUNT(*) as cnt FROM token_requests WHERE user_id=? AND status='Approved'", (user_id,))
    approved_count = c.fetchone()["cnt"]
    c.execute("SELECT COUNT(*) as cnt FROM token_requests WHERE user_id=? AND status='Cancelled'", (user_id,))
    cancelled_count = c.fetchone()["cnt"]

    conn.close()
    stats = get_queue_stats()

    return render_template("user_dashboard.html",
        requests=requests_list,
        pending_count=pending_count,
        approved_count=approved_count,
        cancelled_count=cancelled_count,
        queue_stats=stats,
        avg_service_time=AVG_SERVICE_TIME
    )


@app.route("/request_token", methods=["POST"])
@login_required
def request_token():
    user_id      = session["user_id"]
    service_type = request.form.get("service_type", "").strip()
    description  = request.form.get("description", "").strip()
    if not service_type:
        return redirect(url_for("user_dashboard"))
    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO token_requests (user_id, service_type, description) VALUES (?, ?, ?)",
              (user_id, service_type, description))
    conn.commit()
    conn.close()
    return redirect(url_for("user_dashboard"))


@app.route("/cancel_token/<int:request_id>", methods=["POST"])
@login_required
def cancel_token(request_id):
    """
    User cancels their token.
    - Updates token_request status to Cancelled
    - Updates queue row to Cancelled (stays visible with strikethrough)
    - Reorders remaining queue positions
    """
    user_id = session["user_id"]
    conn = get_db()
    c = conn.cursor()

    # Verify ownership
    c.execute("""
        SELECT tr.id, tr.status, q.id as queue_id, q.status as queue_status
        FROM token_requests tr
        LEFT JOIN queue q ON q.request_id = tr.id
        WHERE tr.id = ? AND tr.user_id = ?
    """, (request_id, user_id))
    req = c.fetchone()

    if not req:
        conn.close()
        return jsonify({"success": False, "message": "Token not found or not yours."})

    if req["status"] not in ("Pending", "Approved"):
        conn.close()
        return jsonify({"success": False, "message": "This token cannot be cancelled."})

    if req["queue_status"] == "Called":
        conn.close()
        return jsonify({"success": False, "message": "Your token is currently being served. Cannot cancel now."})

    # Cancel the request
    c.execute("UPDATE token_requests SET status='Cancelled', updated_at=CURRENT_TIMESTAMP WHERE id=?",
              (request_id,))

    # Cancel queue entry (keep row for visibility)
    if req["queue_id"]:
        c.execute("UPDATE queue SET status='Cancelled', cancelled_at=CURRENT_TIMESTAMP WHERE id=?",
                  (req["queue_id"],))

    conn.commit()
    conn.close()
    reorder_queue()

    return jsonify({"success": True, "message": "Your token has been successfully cancelled."})


@app.route("/api/user/status")
@login_required
def api_user_status():
    """
    AJAX endpoint for user dashboard auto-refresh every 5s.
    Returns token statuses, queue stats, and position-2 alert flag.
    """
    user_id = session["user_id"]
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        SELECT tr.id, tr.service_type, tr.status,
               q.token_number, q.position, q.status as queue_status,
               q.cancelled_at
        FROM token_requests tr
        LEFT JOIN queue q ON q.request_id = tr.id
        WHERE tr.user_id = ?
        ORDER BY tr.created_at DESC
    """, (user_id,))
    requests_list = [dict(r) for r in c.fetchall()]
    conn.close()

    # Position-2 alert: user has a waiting token at position 2
    alert_position2 = any(
        r["position"] == 2 and r["queue_status"] == "Waiting"
        for r in requests_list
    )
    pos2_token = next(
        (r["token_number"] for r in requests_list
         if r["position"] == 2 and r["queue_status"] == "Waiting"),
        None
    )

    stats = get_queue_stats()
    return jsonify({
        "requests": requests_list,
        "queue": stats,
        "alert_position2": alert_position2,
        "pos2_token": pos2_token
    })


# ─────────────────────────────────────────────
# ADMIN ROUTES
# ─────────────────────────────────────────────

@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    error = None
    if "admin" in session:
        return redirect(url_for("admin_dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT * FROM admin WHERE username=? AND password=?",
                  (username, hash_password(password)))
        adm = c.fetchone()
        conn.close()
        if adm:
            session["admin"]      = True
            session["admin_name"] = username
            return redirect(url_for("admin_dashboard"))
        else:
            error = "Invalid admin credentials."
    return render_template("admin_login.html", error=error)


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    session.pop("admin_name", None)
    return redirect(url_for("admin_login"))


@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        SELECT tr.id, tr.service_type, tr.description, tr.status,
               tr.created_at, tr.updated_at,
               u.name, u.email, u.phone,
               q.token_number, q.position, q.status as queue_status,
               q.cancelled_at
        FROM token_requests tr
        JOIN users u ON tr.user_id = u.id
        LEFT JOIN queue q ON q.request_id = tr.id
        ORDER BY tr.created_at DESC
    """)
    all_requests = [dict(r) for r in c.fetchall()]

    c.execute("SELECT COUNT(*) as cnt FROM token_requests WHERE status='Pending'")
    pending_count = c.fetchone()["cnt"]
    c.execute("SELECT COUNT(*) as cnt FROM token_requests WHERE status='Approved'")
    approved_count = c.fetchone()["cnt"]
    c.execute("SELECT COUNT(*) as cnt FROM token_requests WHERE status='Rejected'")
    rejected_count = c.fetchone()["cnt"]
    c.execute("SELECT COUNT(*) as cnt FROM token_requests WHERE status='Cancelled'")
    cancelled_count = c.fetchone()["cnt"]
    c.execute("SELECT COUNT(*) as cnt FROM users")
    user_count = c.fetchone()["cnt"]

    conn.close()
    stats = get_queue_stats()

    return render_template("admin_dashboard.html",
        all_requests=all_requests,
        pending_count=pending_count,
        approved_count=approved_count,
        rejected_count=rejected_count,
        cancelled_count=cancelled_count,
        user_count=user_count,
        queue_stats=stats
    )


@app.route("/admin/approve/<int:request_id>", methods=["POST"])
@admin_required
def approve_token(request_id):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM token_requests WHERE id=?", (request_id,))
    req = c.fetchone()
    if not req or req["status"] != "Pending":
        conn.close()
        return jsonify({"success": False, "message": "Already processed."})

    c.execute("UPDATE token_requests SET status='Approved', updated_at=CURRENT_TIMESTAMP WHERE id=?",
              (request_id,))
    token_number = generate_token_number()
    c.execute("SELECT MAX(position) as mp FROM queue WHERE status='Waiting'")
    pos = (c.fetchone()["mp"] or 0) + 1
    c.execute("INSERT INTO queue (token_number,request_id,user_id,status,position) VALUES (?,?,?,'Waiting',?)",
              (token_number, request_id, req["user_id"], pos))
    conn.commit()

    # Fetch user email and name for notification
    c.execute("SELECT name, email FROM users WHERE id=?", (req["user_id"],))
    user = c.fetchone()
    conn.close()

    # Send approval email
    if user:
        email_token_approved(user["name"], user["email"], token_number, req["service_type"], pos)

    return jsonify({"success": True, "token_number": token_number, "position": pos})


@app.route("/admin/reject/<int:request_id>", methods=["POST"])
@admin_required
def reject_token(request_id):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM token_requests WHERE id=?", (request_id,))
    req = c.fetchone()
    if not req or req["status"] != "Pending":
        conn.close()
        return jsonify({"success": False, "message": "Already processed."})
    c.execute("UPDATE token_requests SET status='Rejected', updated_at=CURRENT_TIMESTAMP WHERE id=?",
              (request_id,))
    # Fetch user for email notification
    c.execute("SELECT u.name, u.email FROM users u JOIN token_requests tr ON u.id=tr.user_id WHERE tr.id=?",
              (request_id,))
    user = c.fetchone()
    conn.commit()
    conn.close()

    # Send rejection email
    if user:
        email_token_rejected(user["name"], user["email"], req["service_type"])

    return jsonify({"success": True})


@app.route("/admin/call_next", methods=["POST"])
@admin_required
def call_next_token():
    """
    1. Complete currently Called token
    2. Call next Waiting token
    3. Reorder queue
    4. Send email to whoever is now at position 1 (they are next up)
    """
    conn = get_db()
    c = conn.cursor()

    # Complete currently Called token
    c.execute("UPDATE queue SET status='Completed', completed_at=CURRENT_TIMESTAMP WHERE status='Called'")

    # Get next Waiting token
    c.execute("SELECT * FROM queue WHERE status='Waiting' ORDER BY position ASC LIMIT 1")
    next_q = c.fetchone()

    if not next_q:
        conn.commit()
        conn.close()
        return jsonify({"success": False, "message": "No tokens in queue."})

    # Mark it as Called
    c.execute("UPDATE queue SET status='Called', called_at=CURRENT_TIMESTAMP WHERE id=?",
              (next_q["id"],))
    conn.commit()
    conn.close()

    # Reorder remaining queue positions
    reorder_queue()

    # ── Send email to whoever is now at position 1 (they are next up) ──
    email_sent = False
    email_to   = None
    conn2 = get_db()
    c2    = conn2.cursor()
    c2.execute("""
        SELECT q.token_number, u.name, u.email, tr.service_type
        FROM queue q
        JOIN users u ON q.user_id = u.id
        JOIN token_requests tr ON q.request_id = tr.id
        WHERE q.status = 'Waiting' AND q.position = 1
        LIMIT 1
    """)
    next_up = c2.fetchone()
    conn2.close()

    if next_up:
        email_to = next_up["email"]
        email_sent, _ = email_next_turn(
            next_up["name"],
            next_up["email"],
            next_up["token_number"],
            next_up["service_type"]
        )

    return jsonify({
        "success":      True,
        "token_number": next_q["token_number"],
        "email_sent":   email_sent,
        "email_to":     email_to
    })


@app.route("/api/admin/queue")
@admin_required
def api_admin_queue():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT tr.id, tr.service_type, tr.status as req_status,
               u.name, u.phone,
               q.token_number, q.position, q.status as queue_status,
               q.added_at, q.cancelled_at
        FROM token_requests tr
        JOIN users u ON tr.user_id = u.id
        LEFT JOIN queue q ON q.request_id = tr.id
        ORDER BY tr.created_at DESC
    """)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    stats = get_queue_stats()
    return jsonify({"requests": rows, "queue": stats})


@app.route("/api/queue/public")
def api_queue_public():
    return jsonify(get_queue_stats())


if __name__ == "__main__":
    init_db()
    print("=" * 55)
    print("  Token Request Management System")
    print("  Running at http://127.0.0.1:5000")
    print("  Admin Login: admin / admin123")
    print("=" * 55)
    app.run(debug=True, port=5000)
