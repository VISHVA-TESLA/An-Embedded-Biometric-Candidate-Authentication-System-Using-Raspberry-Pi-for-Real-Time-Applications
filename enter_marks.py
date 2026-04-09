import sqlite3 
import os 
import csv
 
DB_PATH = os.path.join(os.path.dirname(__file__), 'biometric_exam.db') 
 
 
def enter_marks(barcode, marks): 
    conn = sqlite3.connect(DB_PATH) 
    cursor = conn.cursor() 
 
    cursor.execute("SELECT reg_no FROM exam_sessions WHERE booklet_barcode = ?", (barcode,)) 
    row = cursor.fetchone() 
 
    if not row: 
        return False, "Invalid barcode" 
 
    if not (0 <= marks <= 100): 
        return False, "Marks out of range" 
 
    cursor.execute( 
        "UPDATE exam_sessions SET marks_awarded = ? WHERE booklet_barcode = ?", 
        (marks, barcode) 
    ) 
 
    conn.commit() 
    conn.close() 
 
    return True, f"Marks updated: {marks}" 

def export_results():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT e.booklet_barcode, c.reg_no, c.name, e.marks_awarded 
        FROM exam_sessions e 
        JOIN candidates c ON e.reg_no = c.reg_no
    ''')
    rows = cursor.fetchall()
    conn.close()
    
    export_path = os.path.join(os.path.dirname(__file__), 'exported_results.csv')
    with open(export_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Booklet Barcode', 'Reg No', 'Candidate Name', 'Marks Awarded'])
        writer.writerows(rows)
        
    return True
