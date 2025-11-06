import sqlite3
conn = sqlite3.connect("rfid_data.db")
cur = conn.cursor()
cur.execute("SELECT * FROM rfid_logs")
rows = cur.fetchall()
for row in rows:
    print(row)
conn.close()
