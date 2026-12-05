
import sqlite3
import json
from datetime import datetime

DB_NAME = "goalmaster.db"


def connect():
    return sqlite3.connect(DB_NAME)


def initialise():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                home_team TEXT,
                away_team TEXT,
                prediction TEXT,
                created_at TEXT,
                actual_score TEXT,
                graded INTEGER DEFAULT 0
            )
        """)


def save_prediction(home, away, prediction):
    with connect() as conn:
        cursor = conn.execute("""
            INSERT INTO predictions
            (home_team, away_team, prediction, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            home,
            away,
            json.dumps(prediction),
            datetime.utcnow().isoformat()
        ))
        return cursor.lastrowid


def get_predictions():
    with connect() as conn:
        rows = conn.execute("""
            SELECT id, home_team, away_team, prediction,
                   created_at, actual_score, graded
            FROM predictions
            ORDER BY id DESC
        """).fetchall()

    return [
        {
            "id": row[0],
            "home_team": row[1],
            "away_team": row[2],
            "prediction": json.loads(row[3]),
            "created_at": row[4],
            "actual_score": row[5],
            "graded": bool(row[6])
        }
        for row in rows
    ]


def grade_prediction(prediction_id, actual_score):
    with connect() as conn:
        cursor = conn.execute("""
            UPDATE predictions
            SET actual_score = ?, graded = 1
            WHERE id = ? AND graded = 0
        """, (actual_score, prediction_id))

        return cursor.rowcount == 1


initialise()
