import sqlite3
import os
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "studymate.db")

def get_db_connection():
    """Establish a connection to the SQLite database, ensuring directories exist."""
    db_dir = os.path.dirname(DB_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize all database tables if they do not exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # User Profile Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_profile (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT DEFAULT 'Student',
        streak INTEGER DEFAULT 0,
        study_hours REAL DEFAULT 0.0,
        last_study_date TEXT
    )
    """)

    # Ensure at least one profile exists
    cursor.execute("SELECT COUNT(*) FROM user_profile")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO user_profile (name, streak, study_hours, last_study_date) VALUES ('Student Name', 1, 0.0, ?)", 
                       (datetime.now().strftime("%Y-%m-%d"),))

    # Notes Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT NOT NULL,
        filename TEXT NOT NULL,
        file_path TEXT NOT NULL,
        file_type TEXT NOT NULL,
        page_count INTEGER DEFAULT 0,
        upload_date TEXT NOT NULL,
        is_favorite INTEGER DEFAULT 0,
        content_text TEXT NOT NULL
    )
    """)

    # AI Tutor Chat History
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT NOT NULL, -- 'user' or 'assistant'
        content TEXT NOT NULL,
        timestamp TEXT NOT NULL
    )
    """)

    # AI Notes Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ai_notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        note_id INTEGER NOT NULL,
        note_type TEXT NOT NULL, -- 'Summary', 'Detailed', 'Revision', 'One-Pager', etc.
        content TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
    )
    """)

    # Quizzes Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS quizzes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        note_id INTEGER,
        quiz_type TEXT NOT NULL, -- 'MCQs', 'Short Answers', 'Long Answers', 'Mixed'
        difficulty TEXT NOT NULL, -- 'Easy', 'Medium', 'Hard'
        questions_json TEXT NOT NULL,
        score REAL,
        suggestions TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
    )
    """)

    # Flashcards Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS flashcards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        note_id INTEGER NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        is_difficult INTEGER DEFAULT 0,
        created_at TEXT NOT NULL,
        FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
    )
    """)

    # Important Questions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS important_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        note_id INTEGER NOT NULL,
        category TEXT NOT NULL, -- '2 Marks', '5 Marks', '10 Marks', 'Viva', etc.
        questions_json TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
    )
    """)

    # Study Planner Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS study_plans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subjects_json TEXT NOT NULL,
        exam_date TEXT NOT NULL,
        hours_per_day REAL NOT NULL,
        schedule_json TEXT NOT NULL,
        completion_percentage REAL DEFAULT 0.0,
        created_at TEXT NOT NULL
    )
    """)

    # Daily Study Log (for Analytics)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS daily_analytics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT UNIQUE NOT NULL, -- 'YYYY-MM-DD'
        study_hours REAL DEFAULT 0.0,
        quiz_score REAL DEFAULT 0.0,
        quizzes_taken INTEGER DEFAULT 0,
        notes_uploaded INTEGER DEFAULT 0
    )
    """)

    # Settings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dark_mode INTEGER DEFAULT 0, -- 0 for light, 1 for dark
        language TEXT DEFAULT 'English',
        ai_model TEXT DEFAULT 'gemini-2.5-flash'
    )
    """)

    # Ensure default settings row exists
    cursor.execute("SELECT COUNT(*) FROM settings")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO settings (dark_mode, language, ai_model) VALUES (0, 'English', 'gemini-2.5-flash')")

    conn.commit()
    conn.close()

# ----------------- Helper CRUD Operations -----------------

def get_user_profile():
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM user_profile ORDER BY id LIMIT 1").fetchone()
    conn.close()
    return dict(row) if row else None

def update_user_profile(name=None, streak=None, study_hours=None, last_study_date=None):
    conn = get_db_connection()
    if name is not None:
        conn.execute("UPDATE user_profile SET name = ?", (name,))
    if streak is not None:
        conn.execute("UPDATE user_profile SET streak = ?", (streak,))
    if study_hours is not None:
        conn.execute("UPDATE user_profile SET study_hours = ?", (study_hours,))
    if last_study_date is not None:
        conn.execute("UPDATE user_profile SET last_study_date = ?", (last_study_date,))
    conn.commit()
    conn.close()

def log_study_hours(hours):
    """Log study hours for today and update the user's total hours and streak."""
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db_connection()
    
    # 1. Update daily analytic log
    conn.execute("""
        INSERT INTO daily_analytics (date, study_hours) 
        VALUES (?, ?)
        ON CONFLICT(date) DO UPDATE SET study_hours = study_hours + excluded.study_hours
    """, (today, hours))

    # 2. Update user profile cumulative hours
    profile = conn.execute("SELECT * FROM user_profile LIMIT 1").fetchone()
    if profile:
        new_hours = profile['study_hours'] + hours
        last_date = profile['last_study_date']
        streak = profile['streak']
        
        # Check streak logic
        if last_date != today:
            try:
                last_dt = datetime.strptime(last_date, "%Y-%m-%d")
                today_dt = datetime.strptime(today, "%Y-%m-%d")
                diff = (today_dt - last_dt).days
                if diff == 1:
                    streak += 1
                elif diff > 1:
                    streak = 1
            except Exception:
                streak = 1
        
        conn.execute("UPDATE user_profile SET study_hours = ?, streak = ?, last_study_date = ?", 
                     (new_hours, streak, today))
        
    conn.commit()
    conn.close()

def get_settings():
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM settings LIMIT 1").fetchone()
    conn.close()
    return dict(row) if row else {"dark_mode": 0, "language": "English", "ai_model": "gemini-2.5-flash"}

def update_settings(dark_mode=None, language=None, ai_model=None):
    conn = get_db_connection()
    if dark_mode is not None:
        conn.execute("UPDATE settings SET dark_mode = ?", (dark_mode,))
    if language is not None:
        conn.execute("UPDATE settings SET language = ?", (language,))
    if ai_model is not None:
        conn.execute("UPDATE settings SET ai_model = ?", (ai_model,))
    conn.commit()
    conn.close()

# Notes Operations
def add_note(subject, filename, file_path, file_type, page_count, content_text):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO notes (subject, filename, file_path, file_type, page_count, upload_date, content_text)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (subject, filename, file_path, file_type, page_count, today, content_text))
    note_id = cursor.lastrowid
    
    # Increment uploaded notes count for today
    conn.execute("""
        INSERT INTO daily_analytics (date, notes_uploaded)
        VALUES (?, 1)
        ON CONFLICT(date) DO UPDATE SET notes_uploaded = notes_uploaded + 1
    """, (today,))
    
    conn.commit()
    conn.close()
    return note_id

def get_all_notes():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM notes ORDER BY upload_date DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_note(note_id):
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    conn.close()
    return dict(row) if row else None

def rename_note(note_id, new_filename):
    conn = get_db_connection()
    conn.execute("UPDATE notes SET filename = ? WHERE id = ?", (new_filename, note_id))
    conn.commit()
    conn.close()

def delete_note(note_id):
    conn = get_db_connection()
    note = conn.execute("SELECT file_path FROM notes WHERE id = ?", (note_id,)).fetchone()
    if note and os.path.exists(note['file_path']):
        try:
            os.remove(note['file_path'])
        except Exception:
            pass
    conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()

def toggle_favorite(note_id):
    conn = get_db_connection()
    conn.execute("UPDATE notes SET is_favorite = 1 - is_favorite WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()

# Chat History Operations
def add_chat_message(role, content):
    today = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db_connection()
    conn.execute("INSERT INTO chat_history (role, content, timestamp) VALUES (?, ?, ?)", 
                 (role, content, today))
    conn.commit()
    conn.close()

def get_chat_history():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM chat_history ORDER BY id ASC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def clear_chat_history():
    conn = get_db_connection()
    conn.execute("DELETE FROM chat_history")
    conn.commit()
    conn.close()

# AI Notes (Summaries) Operations
def save_ai_note(note_id, note_type, content):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db_connection()
    conn.execute("""
        INSERT INTO ai_notes (note_id, note_type, content, created_at)
        VALUES (?, ?, ?, ?)
    """, (note_id, note_type, content, today))
    conn.commit()
    conn.close()

def get_ai_notes_by_parent(note_id):
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM ai_notes WHERE note_id = ? ORDER BY id DESC", (note_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# Quiz Operations
def save_quiz(note_id, quiz_type, difficulty, questions_json):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO quizzes (note_id, quiz_type, difficulty, questions_json, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (note_id, quiz_type, difficulty, questions_json, today))
    quiz_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return quiz_id

def submit_quiz_score(quiz_id, score, suggestions):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db_connection()
    conn.execute("UPDATE quizzes SET score = ?, suggestions = ? WHERE id = ?", (score, suggestions, quiz_id))
    
    # Track score in analytics
    conn.execute("""
        INSERT INTO daily_analytics (date, quiz_score, quizzes_taken)
        VALUES (?, ?, 1)
        ON CONFLICT(date) DO UPDATE SET 
            quiz_score = ((quiz_score * quizzes_taken) + excluded.quiz_score) / (quizzes_taken + 1),
            quizzes_taken = quizzes_taken + 1
    """, (today, score))
    
    conn.commit()
    conn.close()

def get_quizzes():
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT q.*, n.filename as note_name, n.subject as subject
        FROM quizzes q
        LEFT JOIN notes n ON q.note_id = n.id
        ORDER BY q.created_at DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def clear_quiz_history():
    conn = get_db_connection()
    conn.execute("DELETE FROM quizzes")
    conn.execute("UPDATE daily_analytics SET quiz_score = 0.0, quizzes_taken = 0")
    conn.commit()
    conn.close()

# Flashcard Operations
def save_flashcards(note_id, cards_list):
    """cards_list is a list of dicts with 'question' and 'answer'"""
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db_connection()
    for card in cards_list:
        conn.execute("""
            INSERT INTO flashcards (note_id, question, answer, is_difficult, created_at)
            VALUES (?, ?, ?, 0, ?)
        """, (note_id, card['question'], card['answer'], today))
    conn.commit()
    conn.close()

def get_flashcards(note_id=None):
    conn = get_db_connection()
    if note_id:
        rows = conn.execute("SELECT * FROM flashcards WHERE note_id = ?", (note_id,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM flashcards").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def toggle_flashcard_difficulty(card_id):
    conn = get_db_connection()
    conn.execute("UPDATE flashcards SET is_difficult = 1 - is_difficult WHERE id = ?", (card_id,))
    conn.commit()
    conn.close()

# Important Questions Operations
def save_important_questions(note_id, category, questions_json):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db_connection()
    conn.execute("""
        INSERT INTO important_questions (note_id, category, questions_json, created_at)
        VALUES (?, ?, ?, ?)
    """, (note_id, category, questions_json, today))
    conn.commit()
    conn.close()

def get_important_questions(note_id=None):
    conn = get_db_connection()
    if note_id:
        rows = conn.execute("SELECT * FROM important_questions WHERE note_id = ?", (note_id,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM important_questions").fetchall()
    conn.close()
    return [dict(r) for r in rows]

# Study Plans Operations
def save_study_plan(subjects, exam_date, hours_per_day, schedule):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO study_plans (subjects_json, exam_date, hours_per_day, schedule_json, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (json.dumps(subjects), exam_date, hours_per_day, json.dumps(schedule), today))
    plan_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return plan_id

def get_latest_study_plan():
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM study_plans ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return dict(row) if row else None

def update_plan_completion(plan_id, percentage):
    conn = get_db_connection()
    conn.execute("UPDATE study_plans SET completion_percentage = ? WHERE id = ?", (percentage, plan_id))
    conn.commit()
    conn.close()

# Analytics Operations
def get_daily_analytics(limit=7):
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM daily_analytics ORDER BY date DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# Reset Operations
def reset_all_data():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notes")
    cursor.execute("DELETE FROM chat_history")
    cursor.execute("DELETE FROM ai_notes")
    cursor.execute("DELETE FROM quizzes")
    cursor.execute("DELETE FROM flashcards")
    cursor.execute("DELETE FROM important_questions")
    cursor.execute("DELETE FROM study_plans")
    cursor.execute("DELETE FROM daily_analytics")
    # Reset profile
    cursor.execute("UPDATE user_profile SET name = 'Student Name', streak = 0, study_hours = 0.0, last_study_date = NULL")
    conn.commit()
    conn.close()

    # Clear uploads folder
    uploads_dir = os.path.join(os.path.dirname(__file__), "uploads")
    if os.path.exists(uploads_dir):
        for f in os.listdir(uploads_dir):
            try:
                os.remove(os.path.join(uploads_dir, f))
            except Exception:
                pass
