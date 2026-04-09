import sqlite3 
import os 
from datetime import datetime 
 
DB_PATH = os.path.join(os.path.dirname(__file__), 'biometric_exam.db') 
 
 
def link_booklet(reg_no, barcode, subject, code, date): 
    conn = sqlite3.connect(DB_PATH) 
    cursor = conn.cursor() 
 
    # Validate candidate 
    cursor.execute("SELECT name FROM candidates WHERE reg_no = ?", (reg_no,)) 
    row = cursor.fetchone() 
 
    if not row: 
        return False, "Candidate missing (not enrolled?)" 
 
    # Prevent duplicate linking 
    cursor.execute("SELECT 1 FROM exam_sessions WHERE booklet_barcode = ?", 
(barcode,)) 
    if cursor.fetchone(): 
        return False, "Barcode already used " 
 
    cursor.execute(''' 
        INSERT INTO exam_sessions  
        (reg_no, subject_name, subject_code, exam_date, booklet_barcode, 
verified_at) 
        VALUES (?, ?, ?, ?, ?, ?) 
    ''', (reg_no, subject, code, date, barcode, datetime.now().isoformat())) 
 
    conn.commit() 
    conn.close() 
 
    return True, f"{barcode} linked to {row[0]}"
