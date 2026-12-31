"""Travel Buddy Finder - Flask application entry point.

Run from the backend/ folder:   python app.py
"""
import hashlib
import secrets
from datetime import datetime
from functools import wraps

from flask import (Flask, flash, jsonify, redirect, render_template, request,
                   session, url_for)
from mysql.connector import Error

from backend.ai_service import ask_ai
from backend.config import Config
from backend.db import get_connection, q
from backend.matching import compute_matches

app = Flask(
    __name__,
    template_folder=str(Config.FRONTEND_DIR / "templates"),
    static_folder=str(Config.FRONTEND_DIR / "static"),
)
app.secret_key = Config.SECRET_KEY


# ── helpers ───────────────────────────────────────────────────────
def sha(password):
    return hashlib.sha256(password.encode()).hexdigest()


def opt(value):
    """Empty form values become NULL (keeps MySQL ENUM columns happy)."""
    value = (value or "").strip()
    return value or None


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "uid" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper


def log_ai(conn, user_id, kind, prompt, response):
    """Store every AI call (never lets a logging failure break the app)."""
    try:
        q(conn,
          "INSERT INTO ai_interactions (user_id, interaction_type, prompt_text, "
          "response_text, model_used, created_at) VALUES (%s,%s,%s,%s,%s,%s)",
          (user_id, kind, prompt[:2000], (response or "")[:4000],
           Config.GROQ_MODEL, datetime.now()), commit=True)
    except Exception:
        pass


def my_profile(uid):
    conn = get_connection()
    if not conn:
        return None
    try:
        return q(conn, "SELECT * FROM travel_profiles WHERE user_id=%s", (uid,), one=True)
    finally:
        conn.close()


# ── health checks (dev only) ──────────────────────────────────────
@app.route("/api/test-db")
def test_db():
    if not Config.DEBUG:
        return jsonify(status="disabled"), 404
    conn = get_connection()
    if not conn:
        return jsonify(status="error", message="Cannot connect to MySQL - check .env"), 500
    try:
        return jsonify(status="ok", users=q(conn, "SELECT COUNT(*) AS n FROM users", one=True)["n"])
    finally:
        conn.close()


@app.route("/api/test-ai")
def test_ai():
    if not Config.DEBUG:
        return jsonify(status="disabled"), 404
    text = ask_ai("Reply with exactly: TravelBuddy AI is working!", max_tokens=30)
    if text:
        return jsonify(status="ok", message=text)
    return jsonify(status="error", message="AI call failed - see terminal"), 500


# ── public pages / auth ───────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        f = request.form
        name, email, pw = f.get("name", "").strip(), f.get("email", "").strip(), f.get("password", "")
        age = f.get("age", "")
        if not (name and email and pw):
            flash("Please fill all required fields.", "error")
            return render_template("register.html")

        conn = get_connection()
        if not conn:
            flash("Database connection failed. Is MySQL running?", "error")
            return render_template("register.html")
        try:
            if q(conn, "SELECT id FROM users WHERE email=%s", (email,), one=True):
                flash("Email already registered.", "error")
                return render_template("register.html")

            username = f"{name.lower().replace(' ', '')[:20]}{secrets.token_hex(2)}"
            uid = q(conn,
                    "INSERT INTO users (full_name, username, email, password_hash, age, gender, "
                    "phone, country, city, bio, created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (name, username, email, sha(pw), int(age) if age.isdigit() else None,
                     opt(f.get("gender")), f.get("phone", ""), f.get("country", ""),
                     f.get("city", ""), f.get("bio", ""), datetime.now()), commit=True)
            session.update(uid=uid, uname=name)
            flash("Registered! Now build your travel profile.", "success")
            return redirect(url_for("profile_setup"))
        except Error as e:
            flash(f"Registration error: {e}", "error")
        finally:
            conn.close()
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        pw = request.form.get("password", "")
        conn = get_connection()
        if not conn:
            flash("Database connection failed. Is MySQL running?", "error")
            return render_template("login.html")
        try:
            user = q(conn, "SELECT * FROM users WHERE email=%s AND password_hash=%s",
                     (email, sha(pw)), one=True)
            if user:
                session.update(uid=user["id"], uname=user["full_name"])
                q(conn, "UPDATE users SET last_login=%s WHERE id=%s",
                  (datetime.now(), user["id"]), commit=True)
                return redirect(url_for("dashboard"))
            flash("Invalid email or password.", "error")
        except Error as e:
            flash(f"Login error: {e}", "error")
        finally:
            conn.close()
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# ── travel profile ────────────────────────────────────────────────
@app.route("/profile-setup", methods=["GET", "POST"])
@login_required
def profile_setup():
    if request.method == "POST":
        f = request.form
        conn = get_connection()
        if not conn:
            flash("Database error.", "error")
            return render_template("profile_setup.html")
        try:
            uid = session["uid"]
            vals = (
                f.get("dest_country", ""), f.get("dest_city", ""), f.get("dest_region", ""),
                opt(f.get("date_from")), opt(f.get("date_to")),
                float(f.get("budget_min") or 0), float(f.get("budget_max") or 0),
                opt(f.get("travel_style")), opt(f.get("accommodation")),
                int(f.get("group_min") or 1), int(f.get("group_max") or 4),
                opt(f.get("pace")), opt(f.get("diet")), opt(f.get("smoking")),
                opt(f.get("alcohol")), opt(f.get("experience")), f.get("languages", ""),
                opt(f.get("trip_purpose")),
                1 if f.get("pet_friendly") else 0, 1 if f.get("child_friendly") else 0,
                1 if f.get("night_owl") else 0, 1 if f.get("early_bird") else 0,
            )
            if q(conn, "SELECT id FROM travel_profiles WHERE user_id=%s", (uid,), one=True):
                q(conn, """UPDATE travel_profiles SET
                    destination_country=%s, destination_city=%s, destination_region=%s,
                    travel_date_from=%s, travel_date_to=%s, budget_min=%s, budget_max=%s,
                    travel_style=%s, accommodation_pref=%s, group_size_min=%s, group_size_max=%s,
                    travel_pace=%s, diet_pref=%s, smoking_pref=%s, alcohol_pref=%s,
                    experience_level=%s, languages_spoken=%s, trip_purpose=%s,
                    pet_friendly=%s, child_friendly=%s, night_owl=%s, early_bird=%s
                    WHERE user_id=%s""", vals + (uid,), commit=True)
            else:
                q(conn, """INSERT INTO travel_profiles (
                    destination_country, destination_city, destination_region,
                    travel_date_from, travel_date_to, budget_min, budget_max,
                    travel_style, accommodation_pref, group_size_min, group_size_max,
                    travel_pace, diet_pref, smoking_pref, alcohol_pref,
                    experience_level, languages_spoken, trip_purpose,
                    pet_friendly, child_friendly, night_owl, early_bird, user_id)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                  vals + (uid,), commit=True)

            q(conn, "DELETE FROM user_interests WHERE user_id=%s", (uid,), commit=True)
            for interest in f.getlist("interests"):
                q(conn, "INSERT INTO user_interests (user_id, interest, strength) VALUES (%s,%s,5)",
                  (uid, interest), commit=True)

            flash("Profile saved!", "success")
            return redirect(url_for("dashboard"))
        except (Error, ValueError) as e:
            flash(f"Profile save error: {e}", "error")
        finally:
            conn.close()
    return render_template("profile_setup.html")


# ── dashboard & matching ──────────────────────────────────────────
@app.route("/dashboard")
@login_required
def dashboard():
    uid = session["uid"]
    conn = get_connection()
    if not conn:
        flash("Database connection failed.", "error")
        return render_template("dashboard.html", user=None, profile=None, matches=[],
                               user_interests=[], req_count=0, buddy_count=0)
    try:
        user = q(conn, "SELECT * FROM users WHERE id=%s", (uid,), one=True)
        profile = q(conn, "SELECT * FROM travel_profiles WHERE user_id=%s", (uid,), one=True)
        interests = q(conn, "SELECT interest FROM user_interests WHERE user_id=%s", (uid,))
        req_count = q(conn, "SELECT COUNT(*) AS n FROM buddy_requests "
                            "WHERE receiver_id=%s AND status='pending'", (uid,), one=True)["n"]
        buddy_count = q(conn, "SELECT COUNT(*) AS n FROM buddy_requests "
                              "WHERE (sender_id=%s OR receiver_id=%s) AND status='accepted'",
                        (uid, uid), one=True)["n"]
        matches = compute_matches(conn, uid, profile, interests) if profile else []
        return render_template("dashboard.html", user=user, profile=profile, matches=matches,
                               user_interests=[i["interest"] for i in interests],
                               req_count=req_count, buddy_count=buddy_count)
    finally:
        conn.close()


@app.route("/view-profile/<int:uid2>")
@login_required
def view_profile(uid2):
    conn = get_connection()
    if not conn:
        return redirect(url_for("dashboard"))
    try:
        user = q(conn, "SELECT * FROM users WHERE id=%s", (uid2,), one=True)
        if not user:
            flash("User not found.", "error")
            return redirect(url_for("dashboard"))
        profile = q(conn, "SELECT * FROM travel_profiles WHERE user_id=%s", (uid2,), one=True)
        interests = q(conn, "SELECT interest, strength FROM user_interests WHERE user_id=%s", (uid2,))
        reviews = q(conn, """SELECT br.*, u.full_name AS reviewer_name FROM buddy_reviews br
                             JOIN users u ON u.id = br.reviewer_id
                             WHERE br.reviewee_id=%s ORDER BY br.created_at DESC""", (uid2,))
        avg = q(conn, "SELECT AVG(rating) AS avg FROM buddy_reviews WHERE reviewee_id=%s",
                (uid2,), one=True)
        return render_template("view_profile.html", user=user, profile=profile,
                               interests=interests, reviews=reviews,
                               avg_rating=avg["avg"] if avg else None)
    finally:
        conn.close()


# ── buddy requests ────────────────────────────────────────────────
@app.route("/api/send-request/<int:rid>", methods=["POST"])
@login_required
def send_request(rid):
    uid = session["uid"]
    if rid == uid:
        return jsonify(ok=False, msg="You cannot send a request to yourself.")
    conn = get_connection()
    if not conn:
        return jsonify(ok=False, msg="Database error")
    try:
        if q(conn, "SELECT id FROM buddy_requests WHERE sender_id=%s AND receiver_id=%s",
             (uid, rid), one=True):
            return jsonify(ok=False, msg="Request already sent")
        sender = q(conn, "SELECT full_name FROM users WHERE id=%s", (uid,), one=True)
        receiver = q(conn, "SELECT full_name FROM users WHERE id=%s", (rid,), one=True)
        if not receiver:
            return jsonify(ok=False, msg="User not found")

        prompt = (f"Write a warm, friendly 2-sentence travel buddy connection request from "
                  f"{sender['full_name']} to {receiver['full_name']}. Casual and excited about "
                  f"travel. No hashtags.")
        ai_intro = ask_ai(prompt, max_tokens=120)
        log_ai(conn, uid, "icebreaker", prompt, ai_intro)

        msg = request.get_json(silent=True) or {}
        q(conn, "INSERT INTO buddy_requests (sender_id, receiver_id, message, ai_intro, created_at) "
                "VALUES (%s,%s,%s,%s,%s)",
          (uid, rid, msg.get("message", ""), ai_intro, datetime.now()), commit=True)
        q(conn, "INSERT INTO notifications (user_id, type, title, body, created_at) "
                "VALUES (%s,'request_received','New Buddy Request',%s,%s)",
          (rid, f"New buddy request from {sender['full_name']}!", datetime.now()), commit=True)
        return jsonify(ok=True, msg="Buddy request sent!", ai_intro=ai_intro)
    except Error as e:
        return jsonify(ok=False, msg=str(e))
    finally:
        conn.close()


@app.route("/requests")
@login_required
def requests_page():
    uid = session["uid"]
    conn = get_connection()
    if not conn:
        return render_template("requests.html", received=[], sent=[])
    try:
        received = q(conn, """
            SELECT br.*, u.full_name AS sender_name, u.age, u.gender,
                   tp.destination_city, tp.destination_country, tp.travel_date_from
            FROM buddy_requests br JOIN users u ON u.id = br.sender_id
            LEFT JOIN travel_profiles tp ON tp.user_id = br.sender_id
            WHERE br.receiver_id=%s ORDER BY br.created_at DESC""", (uid,))
        sent = q(conn, """
            SELECT br.*, u.full_name AS receiver_name, u.age,
                   tp.destination_city, tp.destination_country
            FROM buddy_requests br JOIN users u ON u.id = br.receiver_id
            LEFT JOIN travel_profiles tp ON tp.user_id = br.receiver_id
            WHERE br.sender_id=%s ORDER BY br.created_at DESC""", (uid,))
        return render_template("requests.html", received=received, sent=sent)
    finally:
        conn.close()


@app.route("/respond/<int:rid>/<action>")
@login_required
def respond(rid, action):
    if action not in ("accept", "decline"):
        return redirect(url_for("requests_page"))
    status = "accepted" if action == "accept" else "declined"
    conn = get_connection()
    if conn:
        try:
            q(conn, "UPDATE buddy_requests SET status=%s WHERE id=%s AND receiver_id=%s",
              (status, rid, session["uid"]), commit=True)
        finally:
            conn.close()
    flash(f"Request {status}!", "success")
    return redirect(url_for("requests_page"))


@app.route("/buddies")
@login_required
def buddies():
    uid = session["uid"]
    conn = get_connection()
    if not conn:
        return render_template("buddies.html", buddies=[])
    try:
        rows = q(conn, """
            SELECT u.id, u.full_name, u.age, u.gender, u.bio, u.country,
                   tp.destination_city, tp.destination_country, tp.travel_style
            FROM buddy_requests br
            JOIN users u ON (u.id = br.sender_id OR u.id = br.receiver_id)
            LEFT JOIN travel_profiles tp ON tp.user_id = u.id
            WHERE (br.sender_id=%s OR br.receiver_id=%s) AND br.status='accepted' AND u.id != %s
        """, (uid, uid, uid))
        return render_template("buddies.html", buddies=rows)
    finally:
        conn.close()


# ── AI endpoints ──────────────────────────────────────────────────
@app.route("/api/ai-advice", methods=["POST"])
@login_required
def ai_advice():
    data = request.get_json(silent=True) or {}
    kind = data.get("type", "general")
    profile = my_profile(session["uid"]) or {}
    dest = profile.get("destination_city") or "your destination"
    style = profile.get("travel_style") or "leisure"

    if kind == "tips":
        prompt = (f"Give 4 practical travel tips for solo travelers visiting {dest}. "
                  f"One sentence each, as a numbered list.")
    elif kind == "budget":
        prompt = (f"Estimate a daily budget breakdown for a {style} traveler in {dest}. "
                  f"Cover food, accommodation, transport and activities. Keep it concise.")
    elif kind == "safety":
        prompt = f"Give 3 specific, practical safety tips for solo travelers in {dest}."
    else:
        prompt = (data.get("question") or f"What should I know about visiting {dest}?")[:500]

    reply = ask_ai(prompt)
    conn = get_connection()
    if conn:
        try:
            log_ai(conn, session["uid"], "trip_advice", prompt, reply)
        finally:
            conn.close()
    return jsonify(ok=bool(reply),
                   response=reply or "AI is temporarily unavailable. Check your GROQ_API_KEY and try again.")


@app.route("/api/generate-itinerary", methods=["POST"])
@login_required
def generate_itinerary():
    data = request.get_json(silent=True) or {}
    days = max(1, min(int(data.get("days", 5)), 14))
    profile = my_profile(session["uid"]) or {}
    dest = ", ".join(x for x in (profile.get("destination_city"),
                                 profile.get("destination_country")) if x) or "Bali, Indonesia"
    style = profile.get("travel_style") or "leisure"
    prompt = (f"Create a {days}-day travel itinerary for {dest} for a {style} traveler.\n"
              f"Format each day as:\nDay N: [Title]\nMorning: ...\nAfternoon: ...\nEvening: ...\n"
              f"Be practical and include specific place names.")
    reply = ask_ai(prompt, max_tokens=900)
    conn = get_connection()
    if conn:
        try:
            log_ai(conn, session["uid"], "itinerary", prompt, reply)
        finally:
            conn.close()
    return jsonify(ok=bool(reply), itinerary=reply or "Could not generate itinerary. Please try again.")


@app.route("/api/ai-profile-summary", methods=["POST"])
@login_required
def ai_profile_summary():
    uid = session["uid"]
    conn = get_connection()
    if not conn:
        return jsonify(ok=False)
    try:
        user = q(conn, "SELECT * FROM users WHERE id=%s", (uid,), one=True)
        profile = q(conn, "SELECT * FROM travel_profiles WHERE user_id=%s", (uid,), one=True) or {}
        interests = [i["interest"] for i in
                     q(conn, "SELECT interest FROM user_interests WHERE user_id=%s", (uid,))]
        prompt = (f"Write a compelling 3-sentence travel profile bio for {user['full_name']}, "
                  f"a {user.get('age') or 25}-year-old traveler from {user.get('country') or 'the world'}. "
                  f"Going to {profile.get('destination_city') or 'a new destination'}, prefers "
                  f"{profile.get('travel_style') or 'adventure'} travel, loves: "
                  f"{', '.join(interests[:5]) or 'exploring new places'}. Enthusiastic, no hashtags.")
        summary = ask_ai(prompt, max_tokens=200)
        if summary:
            q(conn, "UPDATE travel_profiles SET ai_summary=%s WHERE user_id=%s",
              (summary, uid), commit=True)
        log_ai(conn, uid, "profile_summary", prompt, summary)
        return jsonify(ok=bool(summary), summary=summary)
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(debug=Config.DEBUG, port=5000)
