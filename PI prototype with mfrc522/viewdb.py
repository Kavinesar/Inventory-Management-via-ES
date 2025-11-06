
import sqlite3

DB_FILE = "rfid_logs.db"

def fetch_all_data():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, timestamp, value FROM sensor_data ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def main():
    try:
        data = fetch_all_data()
        if not data:
            print("No data found in the database.")
            return

        for row in data:

            print(f"{row[0]},{row[1]},{row[2]}")

    except sqlite3.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()
