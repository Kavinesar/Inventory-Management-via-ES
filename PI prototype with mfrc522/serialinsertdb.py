
import serial
import time
import sqlite3
from datetime import datetime

PORT = "/dev/ttyUSB0"
BAUD = 115200
TIMEOUT = 1

DB_FILE = "rfid_logs.db"

def setup_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            value TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def insert_value(value):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO sensor_data (timestamp, value) VALUES (?, ?)", (timestamp, value))
    conn.commit()
    conn.close()

def main():
    setup_database()
    try:
        with serial.Serial(PORT, BAUD, timeout=TIMEOUT) as ser:
            time.sleep(2)
            print("Connected! Reading and saving serial data...\n")
            while True:
                if ser.in_waiting > 0:
                    line = ser.readline().decode('utf-8', errors='ignore').strip()
                    if line:
                        print(f" {line}")
                        insert_value(line)
    except KeyboardInterrupt:
        print("\nStopped by user.")
    except serial.SerialException as e:
        print(f" Serial error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()
