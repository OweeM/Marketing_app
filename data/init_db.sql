-- Create table to store list of products
CREATE TABLE IF NOT EXISTS ItemMaster (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT NOT NULL
);

-- Table to store prices for each product (PTS, PTR, MRP)
CREATE TABLE IF NOT EXISTS RateMaster (
    item_id INTEGER PRIMARY KEY,
    PTS REAL,
    PTR REAL,
    MRP REAL,
    FOREIGN KEY (item_id) REFERENCES ItemMaster(item_id)
);

-- List of stockists
CREATE TABLE IF NOT EXISTS StockistMaster (
    stockist_id INTEGER PRIMARY KEY AUTOINCREMENT,
    stockist_name TEXT NOT NULL,
    address TEXT,
    phone TEXT,
    location TEXT,
    email TEXT
);

-- Sales and stock transactions
CREATE TABLE IF NOT EXISTS "Transaction" (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    stockist_id INTEGER,
    item_id INTEGER,
    type TEXT CHECK(type IN ('sale', 'stock')),
    quantity INTEGER,
    FOREIGN KEY (stockist_id) REFERENCES StockistMaster(stockist_id),
    FOREIGN KEY (item_id) REFERENCES ItemMaster(item_id)
);

-- Monthly summary auto-generated from transactions
CREATE TABLE IF NOT EXISTS MonthlySummary (
    summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
    month TEXT NOT NULL,
    stockist_id INTEGER,
    item_id INTEGER,
    total_sales_qty INTEGER DEFAULT 0,
    total_stock_qty INTEGER DEFAULT 0
);
