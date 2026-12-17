
import sqlite3
import csv
from pathlib import Path

# Get the folder containing this Python file
BASE_DIR = Path(__file__).resolve().parent

# File paths
CSV_FILE = BASE_DIR / "books.csv"
DB_FILE = BASE_DIR / "library.db"

# Connect to SQLite database
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# Create books table
cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    serial_no INTEGER PRIMARY KEY,
    book_name TEXT NOT NULL,
    author TEXT,
    subject TEXT,
    shelf_number TEXT,
    row_number TEXT
)
""")

# Read CSV and insert book records
with open(CSV_FILE, "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    for record in reader:
        cursor.execute("""
        INSERT OR REPLACE INTO books
        (serial_no, book_name, author, subject, shelf_number, row_number)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            int(record["Serial No."]),
            record["Book Name"],
            record["Author"],
            record["Subject"],
            record["Shelf Number (S)"],
            record["Row Number (R)"]
        ))

# Save changes
conn.commit()

# Verify number of records
cursor.execute("SELECT COUNT(*) FROM books")
count = cursor.fetchone()[0]

print(f"Database created successfully!")
print(f"Total books inserted: {count}")

conn.close()
