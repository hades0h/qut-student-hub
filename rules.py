import re, datetime

CAMPUSES = ["Gardens Point (GP)", "Kelvin Grove (KG)", "Online"]
SECTIONS = [
    ("dashboard", "Student Dashboard"),
    ("autogen", "⚡ Smart Auto-Setup"),
    ("units", "My Units & GPA"),
    ("assessments", "Assessments & Deadlines"),
    ("timetable", "Class Timetable"),
    ("finance", "HECS, Fees & Concession"),
    ("profile", "QUT Student ID & Info"),
]
DEGREES = {
    "bit": ("Bachelor of Information Technology", [
        {"code": "IFB104", "name": "Building IT Systems", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "IFB102", "name": "Introduction to Computer Systems", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "IFB105", "name": "Database Management", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "CAB201", "name": "Programming Principles", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
    ]),
    "beng": ("Bachelor of Engineering (Honours)", [
        {"code": "EGB101", "name": "Engineering Design & Professional Practice", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "EGB102", "name": "Fundamentals of Engineering Science", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "EGB103", "name": "Computing & Data for Engineers", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "MZB125", "name": "Introductory Engineering Mathematics", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
    ]),
    "bds": ("Bachelor of Data Science", [
        {"code": "MXB100", "name": "Introduction to Statistical Modelling", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "IFB104", "name": "Building IT Systems", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "CAB201", "name": "Programming Principles", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "MXB105", "name": "Calculus & Differential Equations", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
    ]),
    "bbus": ("Bachelor of Business", [
        {"code": "BSB105", "name": "The Future Enterprise", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "BSB106", "name": "Marketing & Audience Engagement", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "BSB107", "name": "Financial Performance & Decisions", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "BSB108", "name": "Business Economics & Data", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
    ]),
    "blaw": ("Bachelor of Laws (Honours)", [
        {"code": "LLB101", "name": "Introduction to Law", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "LLB102", "name": "Torts", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "LLB103", "name": "Dispute Resolution", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "LLB104", "name": "Contemporary Law & Justice", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
    ]),
    "bnurs": ("Bachelor of Nursing", [
        {"code": "NSB102", "name": "Nursing Practice & Foundations", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "LSB111", "name": "Understanding Disease Concepts", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "NSB104", "name": "Clinical Nursing Practice 1", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "CSB111", "name": "Health, Culture & Society", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
    ]),
    "bdes": ("Bachelor of Design", [
        {"code": "DXB101", "name": "Design Thinking", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "DXB102", "name": "Design & Visualisation", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "DXB103", "name": "Design in Context", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "DXB104", "name": "Design & Fabrication", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
    ]),
    "bed": ("Bachelor of Education (Secondary)", [
        {"code": "EUB101", "name": "Teaching in New Times", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "EUB102", "name": "Understanding Learners", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "EUB103", "name": "Curriculum & Pedagogy", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "EUB104", "name": "Professional Experience 1", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
    ]),
    "bsci": ("Bachelor of Science", [
        {"code": "SEB113", "name": "Quantitative Methods in Science", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "SEB115", "name": "Experimental Science 1", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "BVB101", "name": "Cell & Molecular Biology", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
        {"code": "CVB101", "name": "General Chemistry", "cp": 12, "grade": "ongoing", "semester": "Year 1"},
    ]),
}
QUT_GRADES = [("7", "7 – High Distinction (85–100%)"), ("6", "6 – Distinction (75–84%)"), ("5", "5 – Credit (65–74%)"), ("4", "4 – Pass (50–64%)"), ("3", "3 – Marginal Fail"), ("2", "2 – Fail"), ("ongoing", "Currently Enrolled")]
ASSESS_TYPES = ["Assignment / Project", "Quiz / Online Test", "Lab / Practical", "Mid-Semester Exam", "Final Exam"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
CLASS_TYPES = ["Lecture", "Tutorial", "Workshop", "Practical / Lab"]
TOTAL_DEGREE_CP = 288

def validate(key, d):
    d, e = d or {}, []
    if key == "profile":
        for f, n in [("student_id", "Student Number"), ("full_name", "Full name"), ("course", "Course")]:
            if not str(d.get(f, "")).strip(): e.append(n + " is required")
    elif key == "units" and not d.get("items"): e.append("Add or auto-generate at least one unit")
    elif key == "assessments" and not d.get("items"): e.append("Add or import at least one assessment")
    elif key == "timetable" and not d.get("items"): e.append("Add or import at least one class")
    elif key == "finance" and not d.get("reviewed"): e.append("Confirm your fee & concession status")
    return e

def summary(secs):
    secs = secs or {}
    units, assess, tt = secs.get("units", {}).get("items", []), secs.get("assessments", {}).get("items", []), secs.get("timetable", {}).get("items", [])
    fin, prof = secs.get("finance", {}), secs.get("profile", {})
    graded = [u for u in units if str(u.get("grade")) in ("7", "6", "5", "4", "3", "2")]
    pts = sum(int(u["grade"]) * int(u.get("cp", 12)) for u in graded)
    graded_cp = sum(int(u.get("cp", 12)) for u in graded)
    passed_cp = sum(int(u.get("cp", 12)) for u in graded if int(u["grade"]) >= 4)
    enrolled_cp = sum(int(u.get("cp", 12)) for u in units if str(u.get("grade")) == "ongoing")
    gpa = round(pts / graded_cp, 2) if graded_cp else 0.0
    return {"name": prof.get("full_name") or "QUT Student", "student_id": prof.get("student_id") or "Not set", "course": prof.get("course") or "Select a degree in Smart Auto-Setup", "gpa": gpa, "passed_cp": passed_cp, "enrolled_cp": enrolled_cp, "total_cp": TOTAL_DEGREE_CP, "pct_complete": min(100, round((passed_cp / TOTAL_DEGREE_CP) * 100, 1)), "pending_count": len([a for a in assess if not a.get("done")]), "done_count": len([a for a in assess if a.get("done")]), "classes_count": len(tt), "concession_active": bool(fin.get("translink_concession")), "hecs_submitted": bool(fin.get("hecs_ecaf"))}

def parse_ics(ics_text):
    events = re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", ics_text, flags=re.S)
    tt_items, assess_items = [], []
    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    for ev in events:
        sm, dt, loc = re.search(r"SUMMARY:(.*)", ev), re.search(r"DTSTART[^:]*:(\d{8})(?:T(\d{4}))?", ev), re.search(r"LOCATION:(.*)", ev)
        if not sm or not dt: continue
        title, ymd, hm = sm.group(1).strip().replace("\\,", ","), dt.group(1), dt.group(2)
        room = loc.group(1).strip().replace("\\,", ",") if loc else "GP / Canvas"
        unit_m = re.search(r"\b([A-Z]{3}\d{3})\b", title)
        unit_code = unit_m.group(1) if unit_m else "QUT"
        try:
            d_obj = datetime.date(int(ymd[:4]), int(ymd[4:6]), int(ymd[6:8]))
            day_str, iso_date = day_names[d_obj.weekday()], d_obj.isoformat()
        except ValueError: day_str, iso_date = "Monday", ""
        if any(k in title.lower() for k in ("due", "assign", "quiz", "exam", "test", "submit", "project", "report")):
            assess_items.append({"unit": unit_code, "title": title, "type": "Assignment / Project", "weight": "", "due": iso_date, "score": "", "done": False})
        elif day_str in DAYS:
            tt_items.append({"day": day_str, "time": f"{hm[:2]}:{hm[2:4]}" if hm else "09:00", "unit": unit_code, "kind": "Lecture", "room": room})
    return tt_items, assess_items

def parse_estudent_text(raw_text):
    found = []
    for line in str(raw_text or "").splitlines():
        m = re.search(r"\b([A-Z]{3}\d{3})\b\s*[-–:]?\s*(.+)", line.strip())
        if not m: continue
        code, rest = m.group(1), m.group(2).strip()
        g_m = re.search(r"\b([2-7])\b", rest)
        grade = g_m.group(1) if g_m else "ongoing"
        name = re.sub(r"\b([2-7]|12|HD|DN|CR|PA|Pass|Credit|Distinction|High Distinction)\b", "", rest, flags=re.I).strip(" -–|,")
        found.append({"code": code, "name": name or code, "cp": 12, "grade": grade, "semester": "Imported"})
    return found

def sample_profile():
    return {
        "profile": {"student_id": "n11849201", "full_name": "Isaac Cantor", "qut_email": "isaac.cantor@connect.qut.edu.au", "course": "Bachelor of Engineering (Honours) / Bachelor of IT", "campus": "Gardens Point (GP)", "semester": "Semester 1, 2026"},
        "units": {"items": [{"code": "IFB104", "name": "Building IT Systems", "cp": 12, "grade": "7", "semester": "Sem 2 2025"}, {"code": "EGB101", "name": "Engineering Design & Professional Practice", "cp": 12, "grade": "6", "semester": "Sem 2 2025"}, {"code": "CAB202", "name": "Microprocessors & Digital Systems", "cp": 12, "grade": "ongoing", "semester": "Sem 1 2026"}]},
        "assessments": {"items": [{"unit": "CAB202", "title": "Microcontroller Lab 1", "type": "Lab / Practical", "weight": "20", "due": "2026-04-10", "score": "19/20", "done": True}, {"unit": "IFB104", "title": "Python Automation Project", "type": "Assignment / Project", "weight": "35", "due": "2026-05-02", "score": "", "done": False}]},
        "timetable": {"items": [{"day": "Monday", "time": "09:00 – 11:00", "unit": "CAB202", "kind": "Lecture", "room": "GP-P419"}, {"day": "Thursday", "time": "10:00 – 12:00", "unit": "CAB202", "kind": "Practical / Lab", "room": "GP-O406"}]},
        "finance": {"hecs_ecaf": True, "sa_help": True, "translink_concession": True, "ssaf_paid": True, "hecs_balance": "4850", "reviewed": True},
    }
