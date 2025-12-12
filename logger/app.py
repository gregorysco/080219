import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, jsonify, request

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SURVEY_DB_PATH", os.path.join(APP_DIR, "survey.db"))

app = Flask(__name__)


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS survey_responses (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              created_at_utc TEXT NOT NULL,
              ani TEXT,
              q1 INTEGER,
              q2 INTEGER,
              q3 INTEGER,
              raw_payload TEXT
            );
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_survey_created_at ON survey_responses(created_at_utc);"
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_survey_ani ON survey_responses(ani);")


def _as_int(value):
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


@app.get("/health")
def health():
    return jsonify({"ok": True})


@app.post("/api/survey")
def receive_survey():
    """Receives CVP VXML <data> submissions (form-urlencoded) or JSON."""
    init_db()

    if request.is_json:
        payload = request.get_json(silent=True) or {}
        ani = payload.get("ani")
        q1 = payload.get("q1")
        q2 = payload.get("q2")
        q3 = payload.get("q3")
        raw_payload = str(payload)
    else:
        ani = request.form.get("ani")
        q1 = request.form.get("q1")
        q2 = request.form.get("q2")
        q3 = request.form.get("q3")
        raw_payload = "&".join(
            f"{k}={request.form.get(k)}" for k in sorted(request.form.keys())
        )

    created_at_utc = datetime.now(timezone.utc).isoformat()

    q1i = _as_int(q1)
    q2i = _as_int(q2)
    q3i = _as_int(q3)

    # Minimal validation (keep permissive so the IVR never fails the call)
    if q1i is not None and q1i not in {1, 2, 3, 4, 5}:
        q1i = None
    if q2i is not None and q2i not in set(range(0, 11)):
        q2i = None
    if q3i is not None and q3i not in {1, 2, 3, 4}:
        q3i = None

    with _db() as conn:
        cur = conn.execute(
            """
            INSERT INTO survey_responses (created_at_utc, ani, q1, q2, q3, raw_payload)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (created_at_utc, ani, q1i, q2i, q3i, raw_payload),
        )

    return jsonify({"ok": True, "id": cur.lastrowid})


@app.get("/api/survey/recent")
def recent():
    """Convenience endpoint for quick verification."""
    init_db()
    limit = _as_int(request.args.get("limit")) or 20
    limit = max(1, min(limit, 200))

    with _db() as conn:
        rows = conn.execute(
            """
            SELECT id, created_at_utc, ani, q1, q2, q3
            FROM survey_responses
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return jsonify({"rows": [dict(r) for r in rows]})


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
