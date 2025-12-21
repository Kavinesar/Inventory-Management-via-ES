import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

DB_NAME = "rfid_data.db"

def connect_db():
    return sqlite3.connect(DB_NAME)

def fetch_data():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM rfid_logs")
    rows = cur.fetchall()
    conn.close()
    return rows

def insert_data(uid):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO rfid_logs (uid, timestamp) VALUES (?, ?)",
        (uid, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

def delete_data(row_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM rfid_logs WHERE id = ?", (row_id,))
    conn.commit()
    conn.close()

def load_table():
    for row in table.get_children():
        table.delete(row)

    for row in fetch_data():
        table.insert("", tk.END, values=row)

def add_entry():
    uid = uid_entry.get().strip()
    if not uid:
        messagebox.showwarning("Input Error", "UID cannot be empty")
        return

    insert_data(uid)
    uid_entry.delete(0, tk.END)
    load_table()

def delete_entry():
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Selection Error", "Select a row to delete")
        return

    row = table.item(selected[0])["values"]
    row_id = row[0]

    delete_data(row_id)
    load_table()

root = tk.Tk()
root.title("RFID Database Manager")
root.geometry("700x450")
root.configure(bg="#f0f2f5")

title = tk.Label(
    root,
    text="RFID Database Manager",
    font=("Segoe UI", 18, "bold"),
    bg="#f0f2f5"
)
title.pack(pady=10)

input_frame = tk.Frame(root, bg="#f0f2f5")
input_frame.pack(pady=5)

tk.Label(
    input_frame,
    text="UID:",
    font=("Segoe UI", 11),
    bg="#f0f2f5"
).grid(row=0, column=0, padx=5)

uid_entry = ttk.Entry(input_frame, width=30)
uid_entry.grid(row=0, column=1, padx=5)

ttk.Button(input_frame, text="Add UID", command=add_entry).grid(row=0, column=2, padx=5)
ttk.Button(input_frame, text="Delete Selected", command=delete_entry).grid(row=0, column=3, padx=5)
ttk.Button(input_frame, text="Refresh", command=load_table).grid(row=0, column=4, padx=5)

table_frame = tk.Frame(root)
table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

columns = ("ID", "UID", "Timestamp")
table = ttk.Treeview(table_frame, columns=columns, show="headings")

for col in columns:
    table.heading(col, text=col)
    table.column(col, anchor=tk.CENTER)

table.pack(fill=tk.BOTH, expand=True)

scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=table.yview)
table.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

load_table()

root.mainloop()
