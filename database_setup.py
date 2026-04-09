import sqlite3 
import os 
import logging 
 
logging.basicConfig(level=logging.INFO, format='[DB] %(message)s') 
 
BASE_DIR = os.path.dirname(__file__) 
DB_PATH = os.path.join(BASE_DIR, 'biometric_exam.db') 
 
 
def init_db(): 
    """Initialize DB with required tables. Safe to run multiple times.""" 
    try: 
        conn = sqlite3.connect(DB_PATH) 
        cursor = conn.cursor() 
 
        logging.info("Initializing database...") 
 
        # Stores registered candidates + biometric template 
        cursor.execute(''' 
            CREATE TABLE IF NOT EXISTS candidates ( 
                id INTEGER PRIMARY KEY AUTOINCREMENT, 
                reg_no TEXT UNIQUE NOT NULL, 
                name TEXT NOT NULL, 
                fingerprint_template BLOB, 
                enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP 
            ) 
        ''') 
 
        # Stores per-exam session data 
        cursor.execute(''' 
            CREATE TABLE IF NOT EXISTS exam_sessions ( 
                id INTEGER PRIMARY KEY AUTOINCREMENT, 
                reg_no TEXT NOT NULL, 
                subject_name TEXT NOT NULL, 
                subject_code TEXT NOT NULL, 
                exam_date TEXT NOT NULL, 
                booklet_barcode TEXT UNIQUE, 
                marks_awarded INTEGER DEFAULT NULL, 
                verified_at TIMESTAMP, 
                FOREIGN KEY (reg_no) REFERENCES candidates(reg_no) 
            ) 
        ''') 
 
        conn.commit() 
        logging.info("Database ready") 
 
    except Exception as e: 
        logging.error(f"DB init failed: {e}") 
    finally: 
        conn.close() 
 
 
if __name__ == '__main__': 
    init_db() 
