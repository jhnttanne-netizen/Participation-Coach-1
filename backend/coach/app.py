"""Minimal API (Lesson 24: presentation layer reads from storage). Run: pip install fastapi uvicorn; uvicorn coach.app:app
Authentication is stubbed: in production, LTI launch tells you who the user is and their role. Never trust a client-sent student_id."""
from fastapi import FastAPI, HTTPException, Header
from .pipeline import connect, approve, lesson_summary, record, weakest_item, report_wrong
app = FastAPI(title="Participation Coach")
db = connect("coach.db")

def who(x_user: str, x_role: str):   # stand-in for the LTI session
    return x_user, x_role

@app.get("/students/{student_id}/progress")
def progress(student_id: str, x_user: str = Header(...), x_role: str = Header("student")):
    user, role = who(x_user, x_role)
    if role == "student" and user != student_id: raise HTTPException(403, "Students can read only their own data")
    s = lesson_summary(db, student_id)                # all feedback; each lesson says whether the professor approved it
    if not s: raise HTTPException(404, "No feedback yet")
    last = max(s)
    return {"lessons": s, "record": record(s), "note": "Numbers about my own speaking. Not a grade.",
            "next_focus": weakest_item(db, student_id, last)}

@app.post("/feedback/{feedback_id}/report")
def report(feedback_id: str, x_user: str = Header(...), x_role: str = Header("student")):
    report_wrong(db, feedback_id); return {"status": "reported"}

@app.post("/feedback/{feedback_id}/approve")
def approve_feedback(feedback_id: str, suggestion: str | None = None, x_user: str = Header(...), x_role: str = Header("student")):
    if x_role != "professor": raise HTTPException(403, "Only the professor can approve")
    approve(db, feedback_id, suggestion); return {"status": "approved"}

@app.delete("/students/{student_id}")
def delete_student(student_id: str, x_user: str = Header(...), x_role: str = Header("student")):
    if x_user != student_id and x_role != "admin": raise HTTPException(403)
    db.execute("DELETE FROM students WHERE student_id=?", (student_id,)); db.commit()   # CASCADE removes contributions, feedback, scores, goals
    return {"deleted": student_id}
