from database import get_db, init_db

def seed_data():
    """Insert sample data into the database."""
    # Initialize tables first
    init_db()

    conn = get_db()
    cursor = conn.cursor()

    # Clear existing data and reset autoincrement counters
    tables = ['Partnership', 'MatchRequest', 'Availability', 'Language', 'Student']
    for table in tables:
        cursor.execute(f'DELETE FROM {table}')
        cursor.execute(f"DELETE FROM sqlite_sequence WHERE name='{table}'")

    # ── Students ──────────────────────────────────────────────
    students = [
        ('Alice Johnson', 'alice@university.edu'),
        ('Bob Smith', 'bob@university.edu'),
        ('Charlie Brown', 'charlie@university.edu'),
        ('Diana Prince', 'diana@university.edu'),
        ('Eve Williams', 'eve@university.edu'),
    ]
    cursor.executemany('INSERT INTO Student (name, email) VALUES (?, ?)', students)

    # ── Languages ─────────────────────────────────────────────
    languages = [
        ('JavaScript', 'frontend'),
        ('React', 'frontend'),
        ('Python', 'backend'),
        ('Node.js', 'backend'),
        ('TensorFlow', 'AI'),
        ('PyTorch', 'AI'),
    ]
    cursor.executemany('INSERT INTO Language (name, category) VALUES (?, ?)', languages)

    # ── Availability ──────────────────────────────────────────
    availability = [
        (1, 'Monday', '10:00-12:00'),
        (1, 'Wednesday', '14:00-16:00'),
        (2, 'Monday', '10:00-12:00'),
        (2, 'Tuesday', '09:00-11:00'),
        (3, 'Wednesday', '14:00-16:00'),
        (3, 'Thursday', '13:00-15:00'),
        (4, 'Monday', '10:00-12:00'),
        (4, 'Friday', '10:00-12:00'),
        (5, 'Tuesday', '09:00-11:00'),
        (5, 'Wednesday', '14:00-16:00'),
    ]
    cursor.executemany(
        'INSERT INTO Availability (student_id, day, time_slot) VALUES (?, ?, ?)',
        availability
    )

    # ── Match Requests (some pending for demo) ────────────────
    match_requests = [
        (3, 1, 'pending'),   # Charlie wants a JavaScript partner
        (4, 3, 'pending'),   # Diana wants a Python partner
    ]
    cursor.executemany(
        'INSERT INTO MatchRequest (requester_id, language_id, status) VALUES (?, ?, ?)',
        match_requests
    )

    conn.commit()
    conn.close()
    print("Sample data seeded successfully!")

if __name__ == '__main__':
    seed_data()
