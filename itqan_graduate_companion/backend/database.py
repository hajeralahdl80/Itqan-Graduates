import sqlite3
from pathlib import Path

DB_PATH = Path("itqan.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        specialty TEXT NOT NULL,
        idea TEXT NOT NULL,
        team_size INTEGER DEFAULT 3,
        duration_weeks INTEGER DEFAULT 16,
        evaluation TEXT DEFAULT '',
        proposal TEXT DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        phase TEXT NOT NULL,
        title TEXT NOT NULL,
        role TEXT DEFAULT 'الفريق',
        status TEXT DEFAULT 'قيد الانتظار',
        FOREIGN KEY (project_id) REFERENCES projects(id)
    );

    CREATE TABLE IF NOT EXISTS drafts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        content TEXT NOT NULL,
        audit_report TEXT DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (project_id) REFERENCES projects(id)
    );
    """)
    conn.commit()
    conn.close()
