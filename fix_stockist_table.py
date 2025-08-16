import sqlite3

conn = sqlite3.connect("secondary_sales.db")  # Change to your actual DB file if different
cursor = conn.cursor()

# Add columns if they do not exist
for col in ["address", "phone", "location", "email"]:
    try:
        cursor.execute(f"ALTER TABLE StockistMaster ADD COLUMN {col} TEXT")
    except sqlite3.OperationalError:
        pass  # Column already exists

conn.commit()
conn.close()
print("Columns added (if not already present).")