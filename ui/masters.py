# secondary_sales_app/ui/masters.py

import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
from data.database import get_connection

class ItemMasterScreen:
    def __init__(self, parent, back_callback):
        self.parent = parent
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        tb.Label(self.parent, text="🗂️ Item Master", font=("Helvetica", 18, "bold"), bootstyle="primary").pack(pady=10)

        form_frame = tb.Frame(self.parent)
        form_frame.pack(pady=10)

        tb.Label(form_frame, text="Item Name:", font=("Segoe UI", 10)).grid(row=0, column=0, padx=5, pady=5)
        self.item_name_var = tb.StringVar()
        tb.Entry(form_frame, textvariable=self.item_name_var, width=30).grid(row=0, column=1, padx=5, pady=5)

        tb.Button(form_frame, text="Add Item", command=self.add_item, bootstyle="success").grid(row=0, column=2, padx=5)

        self.item_list = tb.Treeview(self.parent, columns=("ID", "Name"), show="headings", height=10, bootstyle="info")
        self.item_list.heading("ID", text="ID")
        self.item_list.heading("Name", text="Item Name")
        self.item_list.pack(pady=10, fill="x", padx=20)

        self.load_items()
        tb.Button(self.parent, text="🔙 Back", command=self.back_callback, bootstyle="secondary").pack(pady=5)

    def add_item(self):
        name = self.item_name_var.get().strip()
        if not name:
            messagebox.showwarning("Validation", "Item name cannot be empty.")
            return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO ItemMaster (item_name) VALUES (?)", (name,))
        conn.commit()
        conn.close()
        self.item_name_var.set("")
        self.load_items()

    def load_items(self):
        for row in self.item_list.get_children():
            self.item_list.delete(row)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT item_id, item_name FROM ItemMaster")
        for item_id, item_name in cursor.fetchall():
            self.item_list.insert("", "end", values=(item_id, item_name))
        conn.close()

# ------------------------- RATE MASTER ----------------------------

class RateMasterScreen:
    def __init__(self, parent, back_callback):
        self.parent = parent
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        tb.Label(self.parent, text="📦 Rate Master", font=("Helvetica", 18, "bold"), bootstyle="primary").pack(pady=10)

        self.item_var = tb.StringVar()
        self.pts_var = tb.StringVar()
        self.ptr_var = tb.StringVar()
        self.mrp_var = tb.StringVar()

        form = tb.Frame(self.parent)
        form.pack(pady=10)

        fields = [
            ("Item:", self.item_var),
            ("PTS:", self.pts_var),
            ("PTR:", self.ptr_var),
            ("MRP:", self.mrp_var)
        ]

        for i, (label, var) in enumerate(fields):
            tb.Label(form, text=label).grid(row=i, column=0, padx=5, pady=5)
            if label == "Item:":
                self.item_dropdown = tb.Combobox(form, textvariable=var, width=30)
                self.item_dropdown.grid(row=i, column=1, padx=5)
            else:
                tb.Entry(form, textvariable=var).grid(row=i, column=1, padx=5)

        tb.Button(form, text="💾 Save Rate", command=self.save_rate, bootstyle="success").grid(row=4, column=1, pady=10)

        self.rates_tree = tb.Treeview(self.parent, columns=("Item", "PTS", "PTR", "MRP"), show="headings", bootstyle="info")
        for col in ("Item", "PTS", "PTR", "MRP"):
            self.rates_tree.heading(col, text=col)
        self.rates_tree.pack(pady=10, fill="x", padx=20)

        self.load_items()
        self.load_rates()

        tb.Button(self.parent, text="🔙 Back", command=self.back_callback, bootstyle="secondary").pack(pady=5)

    def load_items(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT item_id, item_name FROM ItemMaster")
        self.item_map = {name: id_ for id_, name in cursor.fetchall()}
        self.item_dropdown['values'] = list(self.item_map.keys())
        conn.close()

    def save_rate(self):
        item_name = self.item_var.get()
        if item_name not in self.item_map:
            return

        item_id = self.item_map[item_name]
        try:
            pts = float(self.pts_var.get())
            ptr = float(self.ptr_var.get())
            mrp = float(self.mrp_var.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "PTS, PTR, and MRP must be numbers.")
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO RateMaster (item_id, PTS, PTR, MRP)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(item_id) DO UPDATE SET
                PTS=excluded.PTS,
                PTR=excluded.PTR,
                MRP=excluded.MRP
        """, (item_id, pts, ptr, mrp))
        conn.commit()
        conn.close()
        self.load_rates()

    def load_rates(self):
        for row in self.rates_tree.get_children():
            self.rates_tree.delete(row)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT i.item_name, r.PTS, r.PTR, r.MRP
            FROM RateMaster r
            JOIN ItemMaster i ON r.item_id = i.item_id
        """)
        for item_name, pts, ptr, mrp in cursor.fetchall():
            self.rates_tree.insert("", "end", values=(item_name, pts, ptr, mrp))
        conn.close()

# ------------------------- STOCKIST MASTER ----------------------------

class StockistMasterScreen:
    def __init__(self, parent, back_callback):
        self.parent = parent
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        tb.Label(self.parent, text="🏪 Stockist Master", font=("Helvetica", 18, "bold"), bootstyle="primary").pack(pady=10)

        form_frame = tb.Frame(self.parent)
        form_frame.pack(pady=10)

        fields = [
            ("Name:", "stockist_name_var"),
            ("Address:", "stockist_address_var"),
            ("Phone:", "stockist_phone_var"),
            ("Location:", "stockist_location_var"),
            ("Email:", "stockist_email_var")
        ]

        for i, (label, var_name) in enumerate(fields):
            setattr(self, var_name, tb.StringVar())
            tb.Label(form_frame, text=label).grid(row=i, column=0, padx=5, pady=5)
            tb.Entry(form_frame, textvariable=getattr(self, var_name), width=30).grid(row=i, column=1, padx=5, pady=5)

        tb.Button(form_frame, text="➕ Add Stockist", command=self.add_stockist, bootstyle="success").grid(row=5, column=1, pady=10)

        self.stockist_list = tb.Treeview(
            self.parent,
            columns=("ID", "Name", "Address", "Phone", "Location", "Email"),
            show="headings",
            bootstyle="info"
        )
        for col in ("ID", "Name", "Address", "Phone", "Location", "Email"):
            self.stockist_list.heading(col, text=col)
        self.stockist_list.pack(pady=10, fill="x", padx=20)

        self.load_stockists()
        tb.Button(self.parent, text="🔙 Back", command=self.back_callback, bootstyle="secondary").pack(pady=5)

    def add_stockist(self):
        name = self.stockist_name_var.get().strip()
        address = self.stockist_address_var.get().strip()
        phone = self.stockist_phone_var.get().strip()
        location = self.stockist_location_var.get().strip()
        email = self.stockist_email_var.get().strip()

        if not name:
            messagebox.showwarning("Validation", "Stockist name cannot be empty.")
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO StockistMaster (stockist_name, address, phone, location, email) VALUES (?, ?, ?, ?, ?)",
            (name, address, phone, location, email)
        )
        conn.commit()
        conn.close()

        self.stockist_name_var.set("")
        self.stockist_address_var.set("")
        self.stockist_phone_var.set("")
        self.stockist_location_var.set("")
        self.stockist_email_var.set("")
        self.load_stockists()

    def load_stockists(self):
        for row in self.stockist_list.get_children():
            self.stockist_list.delete(row)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT stockist_id, stockist_name, address, phone, location, email FROM StockistMaster")
        for stockist_id, name, address, phone, location, email in cursor.fetchall():
            self.stockist_list.insert("", "end", values=(stockist_id, name, address, phone, location, email))
        conn.close()
