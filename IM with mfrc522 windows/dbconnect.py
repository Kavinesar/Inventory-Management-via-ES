import serial
import serial.tools.list_ports
import sqlite3
import time

DB_FILE = "rfid_data.db"
TABLE_NAME = "rfid_logs"
PORT = None            
BAUD = 115200          

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uid TEXT UNIQUE,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    return conn, cur

def find_esp_port():
    ports = serial.tools.list_ports.comports()
    for port in ports:
        if any(x in port.description for x in ["USB", "CP210", "CH340", "Arduino", "UART"]):
            return port.device
    return ports[0].device if ports else None

def main():
    
    conn, cur = init_db()

   
    global PORT
    if PORT is None:
        PORT = find_esp_port()
    if not PORT:
        print("NED")
        return

    try:
        with serial.Serial(PORT, BAUD, timeout=1) as ser:
            time.sleep(2)
            while True:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                if not line:
                    continue

                if "UID tag" in line:
                    uid = line.split(":")[-1].strip().replace(" ", "")
                    if uid:
                        try:
                            cur.execute(f"INSERT OR IGNORE INTO {TABLE_NAME} (uid) VALUES (?)", (uid,))
                            conn.commit()
                            print(f"UID {uid} stored in database.")
                        except Exception as e:
                            print(f"Database error: {e}")
                else:
                    print(line)


    finally:
        conn.close()
        print("connection closed.")

if __name__ == "__main__":
    main()
