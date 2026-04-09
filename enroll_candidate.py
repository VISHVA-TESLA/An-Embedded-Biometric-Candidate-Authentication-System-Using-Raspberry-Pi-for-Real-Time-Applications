import sqlite3 
import os 
import serial 
import time 
import logging 
 
logging.basicConfig(level=logging.INFO, format='[ENROLL] %(message)s') 
 
DB_PATH = os.path.join(os.path.dirname(__file__), 'biometric_exam.db') 
SENSOR_PORT = '/dev/ttyUSB0' 
BAUD_RATE = 57600 
 
 
def capture_fingerprint(sensor, retries=3): 
    """Try multiple times because humans never place finger correctly on 
first try.""" 
    for attempt in range(retries): 
        logging.info(f"Capturing fingerprint (Attempt {attempt+1})...") 
 
        sensor.write(b'\xEF\x01\xFF\xFF\xFF\xFF\x01\x00\x03\x01\x00\x05') 
        time.sleep(2) 
 
        response = sensor.read(sensor.in_waiting or 64) 
 
        if len(response) > 10: 
            return response 
 
        logging.warning("Bad capture, retrying...") 
 
    return None 
 
 
def enroll_candidate(reg_no, name): 
    try: 
        sensor = serial.Serial(SENSOR_PORT, BAUD_RATE, timeout=3) 
 
        logging.info(f"Place finger for {name} ({reg_no})") 
        template = capture_fingerprint(sensor) 
 
        sensor.close() 
 
        if template is None: 
            logging.error("Fingerprint capture failed") 
            return False 
 
        conn = sqlite3.connect(DB_PATH) 
        cursor = conn.cursor() 
 
        cursor.execute(''' 
            INSERT OR REPLACE INTO candidates (reg_no, name, 
fingerprint_template) 
            VALUES (?, ?, ?) 
        ''', (reg_no, name, template)) 
 
        conn.commit() 
        conn.close() 
 
        logging.info(f"{name} enrolled successfully") 
        return True 
 
    except serial.SerialException as e: 
        logging.error(f"Sensor error: {e}") 
        return False
