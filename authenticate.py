import sqlite3 
import os 
import serial 
import time 
import numpy as np 
import logging 
 
logging.basicConfig(level=logging.INFO, format='[AUTH] %(message)s') 
 
DB_PATH = os.path.join(os.path.dirname(__file__), 'biometric_exam.db') 
SENSOR_PORT = '/dev/ttyUSB0' 
BAUD_RATE = 57600 
MATCH_THRESHOLD = 0.85 
 
 
def bytes_to_vector(b): 
    """Convert raw bytes → numeric vector (quick hack, not real biometric 
logic)""" 
    return np.frombuffer(b[:128], dtype=np.uint8).astype(float) 
 
 
def cosine_similarity(a, b): 
    dot = np.dot(a, b) 
    norm = np.linalg.norm(a) * np.linalg.norm(b) 
    return dot / norm if norm else 0.0 
 
 
def authenticate_candidate(): 
    try: 
        sensor = serial.Serial(SENSOR_PORT, BAUD_RATE, timeout=3) 
 
        logging.info("Waiting for finger...") 
        sensor.write(b'\xEF\x01\xFF\xFF\xFF\xFF\x01\x00\x03\x01\x00\x05') 
        time.sleep(2) 
 
        live_bytes = sensor.read(sensor.in_waiting or 64) 
        sensor.close() 
 
        if not live_bytes or len(live_bytes) < 10: 
            return None, "Bad scan, try again." 
 
        live_vec = bytes_to_vector(live_bytes) 
 
        conn = sqlite3.connect(DB_PATH) 
        cursor = conn.cursor() 
        cursor.execute("SELECT reg_no, name, fingerprint_template FROM candidates") 
 
        best_match = None 
        best_score = 0 
 
        for reg_no, name, template in cursor.fetchall(): 
            score = cosine_similarity(live_vec, bytes_to_vector(template)) 
 
            if score > best_score: 
                best_score = score 
                best_match = (reg_no, name) 
 
        conn.close() 
 
        if best_score >= MATCH_THRESHOLD: 
            logging.info(f"Match found ({best_score:.2f})") 
            return { 
                "reg_no": best_match[0], 
                "name": best_match[1], 
                "score": best_score 
            }, None 
 
        return None, f"No match (best: {best_score:.2f})" 
 
    except serial.SerialException as e: 
        return None, f"Sensor issue: {e}"
