-- SQLite schema (used by logger/app.py)

CREATE TABLE IF NOT EXISTS survey_responses (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at_utc TEXT NOT NULL,
  ani TEXT,
  q1 INTEGER,
  q2 INTEGER,
  q3 INTEGER,
  raw_payload TEXT
);

CREATE INDEX IF NOT EXISTS idx_survey_created_at ON survey_responses(created_at_utc);
CREATE INDEX IF NOT EXISTS idx_survey_ani ON survey_responses(ani);
