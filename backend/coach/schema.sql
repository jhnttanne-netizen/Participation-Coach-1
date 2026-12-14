-- Data model from the prototype (Lesson 24: RDBMS because the entities are related and need strong schemas).
-- Written to run on SQLite for the demo; on PostgreSQL change INTEGER PRIMARY KEY AUTOINCREMENT to SERIAL/IDENTITY.
CREATE TABLE IF NOT EXISTS students   (student_id TEXT PRIMARY KEY, name TEXT NOT NULL,
  consent_transcript INTEGER NOT NULL DEFAULT 0, consent_audio_video INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS courses    (course_id TEXT PRIMARY KEY, title TEXT NOT NULL, professor TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS lessons    (lesson_id TEXT PRIMARY KEY, course_id TEXT NOT NULL REFERENCES courses, number INTEGER NOT NULL, topic TEXT, date TEXT);
CREATE TABLE IF NOT EXISTS rubric_items (item_id TEXT PRIMARY KEY, criterion TEXT NOT NULL, label TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS contributions (
  contribution_id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students ON DELETE CASCADE,
  lesson_id TEXT NOT NULL REFERENCES lessons, ts TEXT NOT NULL, text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS feedback (
  feedback_id TEXT PRIMARY KEY, contribution_id TEXT NOT NULL UNIQUE REFERENCES contributions ON DELETE CASCADE,
  urgent_suggestion TEXT, strength TEXT, goal_met INTEGER, source TEXT NOT NULL CHECK (source IN ('llm','rules')),
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','approved')), edited_by_professor INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS scores (
  feedback_id TEXT NOT NULL REFERENCES feedback ON DELETE CASCADE, item_id TEXT NOT NULL REFERENCES rubric_items,
  value INTEGER NOT NULL CHECK (value BETWEEN 1 AND 4), reason TEXT, quote TEXT, PRIMARY KEY (feedback_id, item_id));
CREATE TABLE IF NOT EXISTS goals (goal_id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students ON DELETE CASCADE,
  lesson_id TEXT NOT NULL REFERENCES lessons, text TEXT NOT NULL, met INTEGER);
