"""End-to-end demo with no API key: ingest -> score -> professor approves -> student progress. Run: python run_demo.py"""
from coach.pipeline import *
from coach.evaluate import agreement
db = connect()
db.execute("INSERT INTO students VALUES ('s-alex','Alex',1,0)"); db.execute("INSERT INTO courses VALUES ('c1','Global Challenges','Dr. Lee')")
db.execute("INSERT INTO lessons VALUES ('l-07','c1',7,'Global governance','2026-11-02')")
print("turns kept:", ingest_transcript(db, "sample_transcript.csv", "l-07", "s-alex", "Alex"))
score_lesson(db, "l-07", "Why do voluntary climate pledges so often fall short?", "Open one comment with 'My point is...'")
print("student sees right away:", lesson_summary(db, "s-alex"))                # visible, approved = False -> shows "Not approved by professor"
for r in db.execute("SELECT feedback_id FROM feedback"): approve(db, r["feedback_id"])
s = lesson_summary(db, "s-alex"); print("after approval:", s, record(s), "next focus:", weakest_item(db, "s-alex", 7))
ai = [r["value"] for r in db.execute("SELECT value FROM scores ORDER BY feedback_id,item_id")]
prof = [min(4, max(1, v + d)) for v, d in zip(ai, [0, 1, 0, -1] * 11)]            # fake professor scores, only to show the metric
print("agreement vs (fake) professor scores:", agreement(ai, prof))
db.execute("DELETE FROM students WHERE student_id='s-alex'")
print("rows left after deleting the student:", db.execute("SELECT COUNT(*) FROM contributions").fetchone()[0], "contributions,", db.execute("SELECT COUNT(*) FROM scores").fetchone()[0], "scores")
