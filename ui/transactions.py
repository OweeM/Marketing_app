# secondary_sales_app/ui/transactions.py

import tkinter as tk
from tkinter import ttk, messagebox
from data.database import get_connection
from datetime import date

class TransactionEntryScreen:
    def __init__(self, parent, back_callback):
        self.parent = parent
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        ttk.Label(self.parent, text="Transaction Entry", font=("Arial", 16)).pack(pady=10)

        form = ttk.Frame(self.parent)
        form.pack(pady=10)

        # Stockist Dropdown
        ttk.Label(form, text="Stockist:").grid(row=0, column=0, padx=5, pady=5)
        self.stockist_var = tk.StringVar()
        self.stockist_dropdown = ttk.Combobox(form, textvariable=self.stockist_var, width=30, state="readonly")
        self.stockist_dropdown.grid(row=0, column=1)
        self.stockist_dropdown.bind("<<ComboboxSelected>>", self.on_stockist_selected)

        # Date Entry
        ttk.Label(form, text="Date (YYYY-MM-DD):").grid(row=1, column=0)
        self.date_var = tk.StringVar(value=str(date.today()))
        ttk.Entry(form, textvariable=self.date_var, width=30).grid(row=1, column=1)

        # Items Table with Sale and Stock columns
        table_frame = ttk.Frame(self.parent)
        table_frame.pack(pady=10, fill="x", padx=20)
        self.items_table = ttk.Treeview(table_frame, columns=("Item", "Sale Qty", "Stock Qty"), show="headings", height=8)
        self.items_table.heading("Item", text="Item")
        self.items_table.heading("Sale Qty", text="Sale Qty")
        self.items_table.heading("Stock Qty", text="Stock Qty")
        self.items_table.column("Item", width=200)
        self.items_table.column("Sale Qty", width=100)
        self.items_table.column("Stock Qty", width=100)

        # Add vertical scrollbar
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.items_table.yview)
        self.items_table.configure(yscrollcommand=vsb.set)
        self.items_table.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Bind double-click for editing sale or stock quantity
        self.items_table.bind('<Double-1>', self.edit_quantity)

        ttk.Button(self.parent, text="Add Transaction", command=self.add_transaction).pack(pady=5)

        # Transaction Log Table (with scrollbar)
        log_frame = ttk.Frame(self.parent)
        log_frame.pack(pady=10, fill="x", padx=20)
        self.txn_table = ttk.Treeview(log_frame, columns=("Date", "Stockist", "Item", "Type", "Qty"), show="headings", height=8)
        for col in ("Date", "Stockist", "Item", "Type", "Qty"):
            self.txn_table.heading(col, text=col)
        self.txn_table.grid(row=0, column=0, sticky="nsew")
        log_vsb = ttk.Scrollbar(log_frame, orient="vertical", command=self.txn_table.yview)
        self.txn_table.configure(yscrollcommand=log_vsb.set)
        log_vsb.grid(row=0, column=1, sticky="ns")
        log_frame.grid_rowconfigure(0, weight=1)
        log_frame.grid_columnconfigure(0, weight=1)

        ttk.Button(self.parent, text="Back", command=self.back_callback).pack(pady=5)

        self.load_dropdowns()
        self.load_transactions()

    def load_dropdowns(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT stockist_id, stockist_name FROM StockistMaster")
        self.stockist_map = {name: id_ for id_, name in cursor.fetchall()}
        self.stockist_dropdown['values'] = list(self.stockist_map.keys())
        cursor.execute("SELECT item_id, item_name FROM ItemMaster")
        self.item_map = {name: id_ for id_, name in cursor.fetchall()}
        conn.close()

    def on_stockist_selected(self, event=None):
        # Populate items_table with all items and sale/stock qty=0
        self.items_table.delete(*self.items_table.get_children())
        for item_name in self.item_map.keys():
            self.items_table.insert('', 'end', values=(item_name, 0, 0))

    def edit_quantity(self, event):
        # Allow editing the Sale Qty or Stock Qty cell
        item_id = self.items_table.identify_row(event.y)
        col = self.items_table.identify_column(event.x)
        if col not in ['#2', '#3'] or not item_id:
            return
        col_name = "Sale Qty" if col == "#2" else "Stock Qty"
        x, y, width, height = self.items_table.bbox(item_id, col_name)
        value = self.items_table.set(item_id, col_name)
        entry = tk.Entry(self.items_table)
        entry.place(x=x, y=y, width=width, height=height)
        entry.insert(0, value)
        entry.focus()

        def save_edit(event):
            new_val = entry.get()
            try:
                int(new_val)
            except ValueError:
                new_val = "0"
            self.items_table.set(item_id, col_name, new_val)
            entry.destroy()

        entry.bind('<Return>', save_edit)
        entry.bind('<FocusOut>', lambda e: entry.destroy())

    def add_transaction(self):
        stockist = self.stockist_var.get()
        txn_date = self.date_var.get()
        if stockist not in self.stockist_map:
            messagebox.showerror("Error", "Invalid stockist.")
            return
        conn = get_connection()
        cursor = conn.cursor()
        for row_id in self.items_table.get_children():
            item_name, sale_qty, stock_qty = self.items_table.item(row_id, 'values')
            item_id = self.item_map.get(item_name)
            # Insert sale transaction if sale_qty > 0
            try:
                sale_qty = int(sale_qty)
            except ValueError:
                sale_qty = 0
            if sale_qty > 0:
                cursor.execute("""
                    INSERT INTO "Transaction" (date, stockist_id, item_id, type, quantity)
                    VALUES (?, ?, ?, ?, ?)
                """, (txn_date, self.stockist_map[stockist], item_id, "sale", sale_qty))
            # Insert stock transaction if stock_qty > 0
            try:
                stock_qty = int(stock_qty)
            except ValueError:
                stock_qty = 0
            if stock_qty > 0:
                cursor.execute("""
                    INSERT INTO "Transaction" (date, stockist_id, item_id, type, quantity)
                    VALUES (?, ?, ?, ?, ?)
                """, (txn_date, self.stockist_map[stockist], item_id, "stock", stock_qty))
        conn.commit()
        conn.close()
        self.load_transactions()

    def load_transactions(self):
        for row in self.txn_table.get_children():
            self.txn_table.delete(row)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT T.date, S.stockist_name, I.item_name, T.type, T.quantity
            FROM "Transaction" T
            JOIN StockistMaster S ON T.stockist_id = S.stockist_id
            JOIN ItemMaster I ON T.item_id = I.item_id
            ORDER BY T.date DESC
        """)
        for row in cursor.fetchall():
            self.txn_table.insert('', 'end', values=row)
        conn.close()
if __name__ == '__main__':
    root = tk.Tk()
    app = TransactionEntryScreen(root, lambda: root.destroy())
    root.mainloop()