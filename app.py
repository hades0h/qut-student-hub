import json, os, re, sqlite3, datetime
from flask import Flask, g, jsonify, request, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
import rules as R

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.secret_key = os.environ.get("SECRET_KEY", "qut-brisbane-hub-2026-secret-key")

DB = os.environ.get("DB_PATH", "app.db")
EDITABLE = [k for k, _ in R.SECTIONS if k not in ("dashboard", "autogen")]

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close(_):
    d = g.pop("db", None)
    if d: d.close()

def init_db():
    c = sqlite3.connect(DB)
    c.executescript("""
    create table if not exists users(id integer primary key, email text unique not null, pw text not null);
    create table if not exists sections(user_id integer, key text, data text, updated text, primary key(user_id,key));
    """)
    c.commit()
    c.close()

def uid():
    return session.get("uid")

def need_login(f):
    from functools import wraps
    @wraps(f)
    def w(*a, **k):
        if not uid(): return jsonify(error="Not signed in"), 401
        return f(*a, **k)
    return w

def load(u):
    rows = db().execute("select key,data from sections where user_id=?", (u,)).fetchall()
    return {r["key"]: json.loads(r["data"]) for r in rows}

def save_sec(u, key, data):
    db().execute("insert or replace into sections values(?,?,?,?)", (u, key, json.dumps(data), datetime.datetime.utcnow().isoformat()))
    db().commit()

def build(u):
    secs = load(u)
    status, errors = {}, {}
    for k in EDITABLE:
        errors[k] = R.validate(k, secs.get(k))
        status[k] = not errors[k]
    status["dashboard"] = True
    status["autogen"] = True
    return {"sections": secs, "status": status, "errors": errors, "summary": R.summary(secs)}

@app.get("/")
def index():
    return send_from_directory("static", "index.html")

@app.get("/api/config")
def config():
    return jsonify(
        sections=R.SECTIONS, campuses=R.CAMPUSES, grades=R.QUT_GRADES,
        assess_types=R.ASSESS_TYPES, days=R.DAYS, class_types=R.CLASS_TYPES,
        degrees={k: v[0] for k, v in R.DEGREES.items()},
    )

@app.post("/api/register")
def register():
    j = request.get_json(force=True)
    email, pw = str(j.get("email", "")).strip().lower(), str(j.get("password", ""))
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email): return jsonify(error="Enter a valid email"), 400
    if len(pw) < 8: return jsonify(error="Password must be at least 8 characters"), 400
    try:
        cur = db().execute("insert into users(email,pw) values(?,?)", (email, generate_password_hash(pw)))
        db().commit()
    except sqlite3.IntegrityError:
        return jsonify(error="Email already registered"), 409
    session["uid"] = cur.lastrowid
    return jsonify(email=email)

@app.post("/api/login")
def login():
    j = request.get_json(force=True)
    r = db().execute("select * from users where email=?", (str(j.get("email", "")).strip().lower(),)).fetchone()
    if not r or not check_password_hash(r["pw"], str(j.get("password", ""))): return jsonify(error="Wrong email or password"), 401
    session["uid"] = r["id"]
    return jsonify(email=r["email"])

@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)

@app.get("/api/me")
def me():
    if not uid(): return jsonify(email=None)
    r = db().execute("select email from users where id=?", (uid(),)).fetchone()
    return jsonify(email=r["email"] if r else None)

@app.get("/api/application")
@need_login
def application():
    return jsonify(build(uid()))

@app.put("/api/section/<key>")
@need_login
def save(key):
    if key not in EDITABLE: return jsonify(error="Unknown section"), 404
    save_sec(uid(), key, request.get_json(force=True).get("data", {}))
    return jsonify(build(uid()))

@app.post("/api/generate/degree")
@need_login
def gen_degree():
    j = request.get_json(force=True)
    deg_key = j.get("degree")
    if deg_key not in R.DEGREES: return jsonify(error="Pick a valid QUT degree"), 400
    deg_name, units = R.DEGREES[deg_key]
    secs = load(uid())
    prof = secs.get("profile", {})
    prof["course"] = deg_name
    if j.get("student_id"): prof["student_id"] = j["student_id"]
    if j.get("full_name"): prof["full_name"] = j["full_name"]
    save_sec(uid(), "profile", prof)
    save_sec(uid(), "units", {"items": units})
    return jsonify(build(uid()))

@app.post("/api/generate/ics")
@need_login
def gen_ics():
    j = request.get_json(force=True)
    tt, assess = R.parse_ics(j.get("ics", ""))
    if not tt and not assess: return jsonify(error="No QUT events found in that .ics file"), 400
    secs = load(uid())
    if tt: save_sec(uid(), "timetable", {"items": secs.get("timetable", {}).get("items", []) + tt})
    if assess: save_sec(uid(), "assessments", {"items": secs.get("assessments", {}).get("items", []) + assess})
    return jsonify(build(uid()))

@app.post("/api/generate/estudent")
@need_login
def gen_estudent():
    j = request.get_json(force=True)
    units = R.parse_estudent_text(j.get("text", ""))
    if not units: return jsonify(error="Could not find any QUT unit codes (e.g. IFB104)"), 400
    secs = load(uid())
    save_sec(uid(), "units", {"items": secs.get("units", {}).get("items", []) + units})
    return jsonify(build(uid()))

@app.post("/api/autofill")
@need_login
def autofill():
    for key, data in R.sample_profile().items():
        save_sec(uid(), key, data)
    return jsonify(build(uid()))

@app.post("/api/reset")
@need_login
def reset_app():
    db().execute("delete from sections where user_id=?", (uid(),))
    db().commit()
    return jsonify(build(uid()))

init_db()
if __name__ == "__main__":
    app.run(debug=True, port=5000)
