import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'biometric_exam.db')

def seed_data():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Insert Candidates
    # Note: os.urandom(128) simulates the biometric fingerprint template blob
    candidates = [
        ('2023CS001', 'Arjun Kumar', os.urandom(128)),
        ('2023CS002', 'Priya Sharma', os.urandom(128)),
        ('2023CS003', 'Rahul Verma', os.urandom(128))
    ]
    cursor.executemany("INSERT OR REPLACE INTO candidates (reg_no, name, fingerprint_template) VALUES (?, ?, ?)", candidates)
    
    # Insert Exam Sessions & Link Booklets
    exam_date = '2025-09-06'
    verified_at = datetime.now().isoformat()
    sessions = [
        ('2023CS001', 'Data Structures', 'CS301', exam_date, 'BK-2025-00123', verified_at),
        ('2023CS002', 'Data Structures', 'CS301', exam_date, 'BK-2025-00124', verified_at),
        ('2023CS003', 'Data Structures', 'CS301', exam_date, 'BK-2025-00125', verified_at)
    ]
    cursor.executemany('''
        INSERT OR IGNORE INTO exam_sessions 
        (reg_no, subject_name, subject_code, exam_date, booklet_barcode, verified_at) 
        VALUES (?, ?, ?, ?, ?, ?)
    ''', sessions)
    
    # Enter Marks
    marks = [
        (87, 'BK-2025-00123'),
        (74, 'BK-2025-00124'),
        (91, 'BK-2025-00125')
    ]
    cursor.executemany("UPDATE exam_sessions SET marks_awarded = ? WHERE booklet_barcode = ?", marks)
    
    conn.commit()
    conn.close()
    print("Sample data successfully loaded into the database.")

if __name__ == '__main__':
    from database_setup import init_db
    init_db()  # Ensure database and tables exist first
    seed_data()
