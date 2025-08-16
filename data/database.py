# secondary_sales_app/data/database.py

import sqlite3
import os

DB_PATH = "secondary_sales.db"
INIT_SQL = "data/init_db.sql"

def get_connection():
    return sqlite3.connect(DB_PATH)

def initialize_database():
    if not os.path.exists(INIT_SQL):
        raise FileNotFoundError("init_db.sql not found. Please check your data folder.")
    with open(INIT_SQL, "r") as f:
        sql_script = f.read()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript(sql_script)
    conn.commit()
    conn.close()

def fetch_monthly_summary_data():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT month, SUM(total_sales_qty) AS total_sales, SUM(total_stock_qty) AS total_qty
        FROM MonthlySummary
        GROUP BY month
        ORDER BY month DESC
    """)
    data = cursor.fetchall()
    conn.close()
    return data

def fetch_reports_data():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT S.stockist_name, I.item_name, M.total_sales_qty, M.rate, (M.total_sales_qty * M.rate) AS amount
        FROM MonthlySummary M
        JOIN StockistMaster S ON M.stockist_id = S.stockist_id
        JOIN ItemMaster I ON M.item_id = I.item_id
        -- You can add WHERE or ORDER BY clauses if needed
    """)
    data = cursor.fetchall()
    conn.close()
    return data

# If you use __all__ for exports, add:
__all__ = [
    'fetch_monthly_summary_data',
    'fetch_reports_data',
]

if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully.")