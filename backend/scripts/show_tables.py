"""Print every table in the SQLite database and its row count.

Run from the backend folder:  python scripts\show_tables.py
"""
import sqlite3
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "agri_assistant.db"
conn = sqlite3.connect(path)
tables = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
).fetchall()

if not tables:
    print(f"No tables found in {path}. Start the backend once so it can create them.")

for (name,) in tables:
    count = conn.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
    print(f"{name}: {count} rows")
conn.close()
