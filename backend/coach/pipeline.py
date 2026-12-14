"""Backstage steps 1 to 6 as plain functions (Lesson 24: ingestion -> processing -> storage -> analytics -> presentation)."""
import csv, sqlite3, uuid
from pathlib import Path
from .rubric import RUBRIC, ITEM_IDS
from .scorer import score_turn

def connect(path=":memory:"):
    db = sqlite3.connect(path); db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("CREATE TABLE IF NOT EXISTS error_reports (feedback_id TEXT PRIMARY KEY, ts TEXT)")
    db.executescript((Path(__file__).with_name("schema.sql")).read_text())
    for cid, items in RUBRIC.items():
        for i, label in enumerate(items):
            db.execute("INSERT OR IGNORE INTO rubric_items VALUES (?,?,?)", (f"{cid}.{i}", cid, label))
    return db

# 1-2. INGEST + PROCESS: read a transcript export (time, speaker, text) and keep only the student's own turns.
def ingest_transcript(db, csv_path, lesson_id, student_id, student_label):
    kept = 0
    with open(csv_path, newline="", encoding="utf8") as f:
        for row in csv.DictReader(f):
            if row["speaker"].strip().lower() == student_label.lower():   # classmates' lines are dropped, never stored
                db.execute("INSERT INTO contributions VALUES (?,?,?,?,?)",
                           (f"c-{uuid.uuid4().hex[:8]}", student_id, lesson_id, row["time"], row["text"].strip()))
                kept += 1
    db.commit(); return kept

# 3-4. SCORE + STORE a DRAFT. Nothing is visible to the student yet.
def score_lesson(db, lesson_id, question, goal, use_llm=True):
    for c in db.execute("SELECT * FROM contributions WHERE lesson_id=? AND contribution_id NOT IN (SELECT contribution_id FROM feedback)", (lesson_id,)).fetchall():
        r, src = score_turn(c["text"], question, goal, use_llm)
        fid = "f-" + c["contribution_id"][2:]
        db.execute("INSERT INTO feedback VALUES (?,?,?,?,?,?, 'draft', 0)", (fid, c["contribution_id"], r["urgent"], r["strength"], int(r["goal_met"]), src))
        for crit in RUBRIC:
            for i, v in enumerate(r[crit]["items"]):
                db.execute("INSERT INTO scores VALUES (?,?,?,?,?)", (fid, f"{crit}.{i}", v, r[crit]["why"], r[crit]["quote"]))
    db.commit()

# 5. PROFESSOR APPROVAL (optional): changes the label from 'Not approved by professor' to 'Approved by Dr. Lee'. It never hides feedback.
def approve(db, feedback_id, edited_suggestion=None):
    if edited_suggestion:
        db.execute("UPDATE feedback SET urgent_suggestion=?, edited_by_professor=1 WHERE feedback_id=?", (edited_suggestion, feedback_id))
    db.execute("UPDATE feedback SET status='approved' WHERE feedback_id=?", (feedback_id,)); db.commit()

# 6. ANALYTICS (Lesson 23): descriptive = skill level per lesson; diagnostic = weakest rubric item; prescriptive = next goal.
# Students see their feedback right away. Each lesson carries an "approved" flag so the screen can show
# "Not approved by professor" or "Approved by Dr. Lee". No grade is calculated.
def lesson_summary(db, student_id):
    q = """SELECT l.number, r.criterion, AVG(s.value) AS v, COUNT(DISTINCT c.contribution_id) AS n,
                  MIN(CASE WHEN f.status='approved' THEN 1 ELSE 0 END) AS approved
           FROM contributions c JOIN lessons l USING(lesson_id) JOIN feedback f USING(contribution_id)
           JOIN scores s USING(feedback_id) JOIN rubric_items r USING(item_id)
           WHERE c.student_id=? GROUP BY l.number, r.criterion ORDER BY l.number"""
    out = {}
    for row in db.execute(q, (student_id,)):
        d = out.setdefault(row["number"], {"n": row["n"], "approved": bool(row["approved"])})
        d[row["criterion"]] = round(row["v"], 1)
        d["approved"] = d["approved"] and bool(row["approved"])
    for d in out.values(): d["skill_level"] = round(sum(d[c] for c in RUBRIC) / 3, 1)
    return out

def weakest_item(db, student_id, lesson_number):
    row = db.execute("""SELECT r.label, AVG(s.value) v FROM contributions c JOIN lessons l USING(lesson_id) JOIN feedback f USING(contribution_id)
        JOIN scores s USING(feedback_id) JOIN rubric_items r USING(item_id) WHERE c.student_id=? AND l.number=? AND s.item_id != 'content.3'
        GROUP BY r.label ORDER BY v LIMIT 1""", (student_id, lesson_number)).fetchone()
    return row["label"] if row else None

def record(summary, goal_comments=2):
    """My participation record: counts from my own speaking only. Not a grade, and not compared with classmates."""
    lessons = len(summary)
    return {"lessons": lessons, "spoke_in": sum(1 for d in summary.values() if d["n"] > 0),
            "goal_met_in": sum(1 for d in summary.values() if d["n"] >= goal_comments),
            "comments": sum(d["n"] for d in summary.values()), "goal_comments": goal_comments}

def report_wrong(db, feedback_id):
    """Student (or professor) flags an AI score as wrong; stored for the quality log."""
    db.execute("UPDATE feedback SET edited_by_professor = edited_by_professor WHERE feedback_id=?", (feedback_id,))
    db.execute("INSERT OR REPLACE INTO error_reports VALUES (?, datetime('now'))", (feedback_id,)); db.commit()
