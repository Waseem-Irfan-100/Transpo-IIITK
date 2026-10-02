"""
export_db_to_csv.py
Exports all tables from transpo.db to CSV files.
"""
import sqlite3
import csv
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "backend", "app", "transpo.db")
OUT_DIR = os.path.join(os.path.dirname(__file__), "data", "db_export")
os.makedirs(OUT_DIR, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
tables = [row[0] for row in cursor.fetchall()]
print(f"Found {len(tables)} tables: {tables}\n")

for table in tables:
    cursor.execute(f"SELECT * FROM {table}")
    rows = cursor.fetchall()
    if not rows:
        print(f"  {table}: (empty)")
        continue
    cols = rows[0].keys()
    out_path = os.path.join(OUT_DIR, f"{table}.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        for row in rows:
            writer.writerow(dict(row))
    print(f"  {table}: {len(rows)} rows -> {out_path}")

conn.close()
print(f"\nAll CSVs saved to: {OUT_DIR}")
