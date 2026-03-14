import sqlite3
import os

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coding_partner.db')

def get_db():
    """Create and return a database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    """Initialize the database and create all tables."""
    conn = get_db()
    cursor = conn.cursor()

    # Student table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Student (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    ''')

    # Language table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Language (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL CHECK(category IN ('frontend', 'backend', 'AI'))
        )
    ''')

    # Availability table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Availability (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            day TEXT NOT NULL,
            time_slot TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES Student(id)
        )
    ''')

    # MatchRequest table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS MatchRequest (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            requester_id INTEGER NOT NULL,
            language_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending'
                CHECK(status IN ('pending', 'matched', 'cancelled')),
            FOREIGN KEY (requester_id) REFERENCES Student(id),
            FOREIGN KEY (language_id) REFERENCES Language(id)
        )
    ''')

    # Partnership table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Partnership (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student1_id INTEGER NOT NULL,
            student2_id INTEGER NOT NULL,
            language_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            FOREIGN KEY (student1_id) REFERENCES Student(id),
            FOREIGN KEY (student2_id) REFERENCES Student(id),
            FOREIGN KEY (language_id) REFERENCES Language(id)
        )
    ''')

    conn.commit()
    conn.close()
    print("Database initialized successfully. All tables created.")

if __name__ == '__main__':
    init_db()
