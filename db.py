"""SQLite layer for studentsDB.sqlite3: the three tables and the CRUD operations."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).parent / "studentsDB.sqlite3"
TABLES = ("students", "courses", "enrollments")

# INTEGER PRIMARY KEY restarts ids at 1 once a table is empty, so the demo prompts can be replayed.
SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY,
    name       TEXT NOT NULL,
    address    TEXT,
    email      TEXT
);
CREATE TABLE IF NOT EXISTS courses (
    course_id   INTEGER PRIMARY KEY,
    course_name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    course_fees REAL,
    duration    TEXT
);
CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id INTEGER PRIMARY KEY,
    enroll_date   TEXT NOT NULL DEFAULT CURRENT_DATE,
    course_id     INTEGER NOT NULL REFERENCES courses(course_id),
    student_id    INTEGER NOT NULL REFERENCES students(student_id) ON DELETE CASCADE
);
"""

# Fees and duration used when a course is first added to `courses`.
COURSE_FEES = {
    "react": (15000, "3 months"),
    "angular": (14000, "3 months"),
    "python": (12000, "2 months"),
    "java": (13000, "3 months"),
}


@contextmanager
def get_conn():
    """Connection with foreign keys on; commits on success, rolls back on error."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        conn.executescript(SCHEMA)


def _course_id(conn, course_name):
    """Id of the course, inserting it into `courses` first if it is new."""
    row = conn.execute("SELECT course_id FROM courses WHERE course_name = ?", (course_name,)).fetchone()
    if row:
        return row["course_id"]
    fees, duration = COURSE_FEES.get(course_name.lower(), (None, None))
    return conn.execute(
        "INSERT INTO courses (course_name, course_fees, duration) VALUES (?, ?, ?)",
        (course_name, fees, duration),
    ).lastrowid


def _check_student(conn, student_id):
    if conn.execute("SELECT 1 FROM students WHERE student_id = ?", (student_id,)).fetchone() is None:
        raise ValueError(f"No student found with id {student_id}.")


def insert_student(name, address, email, course_name):
    """Split one request across students, courses (if the course is new) and enrollments."""
    if not name:
        raise ValueError("Please tell me the student's name.")
    with get_conn() as conn:
        student_id = conn.execute(
            "INSERT INTO students (name, address, email) VALUES (?, ?, ?)", (name, address, email)
        ).lastrowid
        if course_name:
            conn.execute(
                "INSERT INTO enrollments (course_id, student_id) VALUES (?, ?)",
                (_course_id(conn, course_name), student_id),
            )
    return student_id


def get_enrollment_details(student_id):
    """Name, address, email, course, fees, enrollment_id and enrollment_date of one student."""
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT s.student_id, s.name, s.address, s.email, c.course_name AS course,
                      c.course_fees AS fees, e.enrollment_id, e.enroll_date AS enrollment_date
               FROM students s
               LEFT JOIN enrollments e ON e.student_id = s.student_id
               LEFT JOIN courses c ON c.course_id = e.course_id
               WHERE s.student_id = ?""",
            (student_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def update_student(student_id, name=None, address=None, email=None, course_name=None):
    """Change only the fields given. Each student has one enrollment, so a new course replaces it."""
    with get_conn() as conn:
        _check_student(conn, student_id)
        fields = {column: value for column, value in (("name", name), ("address", address), ("email", email)) if value}
        if fields:
            # Column names come from the fixed tuple above, never from user input.
            assignments = ", ".join(f"{column} = ?" for column in fields)
            conn.execute(f"UPDATE students SET {assignments} WHERE student_id = ?", (*fields.values(), student_id))
        if course_name:
            course_id = _course_id(conn, course_name)
            moved = conn.execute("UPDATE enrollments SET course_id = ? WHERE student_id = ?", (course_id, student_id))
            if moved.rowcount == 0:
                conn.execute("INSERT INTO enrollments (course_id, student_id) VALUES (?, ?)", (course_id, student_id))


def delete_student(student_id):
    """Delete the student and their dependent enrollments in one transaction."""
    with get_conn() as conn:
        _check_student(conn, student_id)
        conn.execute("DELETE FROM enrollments WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM students WHERE student_id = ?", (student_id,))


def fetch_table(table):
    if table not in TABLES:
        raise ValueError(f"Unknown table: {table}")
    with get_conn() as conn:
        return pd.read_sql_query(f"SELECT * FROM {table}", conn)
