import tkinter as tk
from tkinter import ttk, messagebox
from data.database import get_connection, fetch_monthly_summary_data  # Ensure fetch_monthly_summary_data exists

class MonthlySummaryScreen:
    def __init__(self, parent, back_callback):
        self.parent = parent
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        title = ttk.Label(self.parent, text="📊 Monthly Summary Compilation", font=("Segoe UI", 18, "bold"), background="#f2f2f2", foreground="#333")
        title.pack(pady=(20, 10))

        # Style configuration
        style = ttk.Style()
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.map("Treeview", background=[("selected", "#b0d6ff")])

        form = ttk.Frame(self.parent)
        form.pack(pady=10)

        ttk.Label(form, text="Month (YYYY-MM):", font=("Segoe UI", 10)).grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.month_var = tk.StringVar()
        month_entry = ttk.Entry(form, textvariable=self.month_var, width=20)
        month_entry.grid(row=0, column=1, padx=5, pady=5)
        month_entry.focus()

        gen_btn = ttk.Button(form, text="Generate Summary", command=self.compile_summary)
        gen_btn.grid(row=0, column=2, padx=10, pady=5)

        show_summary_btn = ttk.Button(form, text="Show Summary Table", command=self.show_summary_table)
        show_summary_btn.grid(row=0, column=3, padx=10, pady=5)

        # Detailed table (per stockist/item)
        columns = ("Month", "Stockist", "Item", "Sales", "Stock")
        self.summary_table = ttk.Treeview(self.parent, columns=columns, show="headings")
        for col in columns:
            self.summary_table.heading(col, text=col)
            self.summary_table.column(col, anchor="center", stretch=True)
        self.summary_table.pack(pady=15, fill="x", padx=30)
        self.summary_table.tag_configure('oddrow', background='#f9f9f9')
        self.summary_table.tag_configure('evenrow', background='#e0e0e0')

        # Overall summary table (month totals)
        summary_cols = ('Month', 'Total Sales', 'Total Quantity')
        self.monthly_tree = ttk.Treeview(self.parent, columns=summary_cols, show='headings')
        for col in summary_cols:
            self.monthly_tree.heading(col, text=col)
            self.monthly_tree.column(col, anchor='center', stretch=True)
        self.monthly_tree.tag_configure('oddrow', background='#f9f9f9')
        self.monthly_tree.tag_configure('evenrow', background='#e0e0e0')
        self.monthly_tree.pack_forget()  # Hide initially

        back_btn = ttk.Button(self.parent, text="← Back", command=self.back_callback)
        back_btn.pack(pady=10)

    def compile_summary(self):
        month_input = self.month_var.get().strip()
        if not month_input or len(month_input) != 7 or month_input[4] != '-':
            messagebox.showerror("Input Error", "Please enter month in YYYY-MM format.")
            return

        conn = get_connection()
        cursor = conn.cursor()

        # Remove existing summary for that month
        cursor.execute("DELETE FROM MonthlySummary WHERE month = ?", (month_input,))

        # Aggregate transactions by stockist + item
        cursor.execute("""
            SELECT
                ? as month,
                T.stockist_id,
                T.item_id,
                SUM(CASE WHEN T.type='sale' THEN T.quantity ELSE 0 END),
                SUM(CASE WHEN T.type='stock' THEN T.quantity ELSE 0 END)
            FROM "Transaction" T
            WHERE strftime('%Y-%m', T.date) = ?
            GROUP BY T.stockist_id, T.item_id
        """, (month_input, month_input))

        rows = cursor.fetchall()
        for row in rows:
            cursor.execute("""
                INSERT INTO MonthlySummary (month, stockist_id, item_id, total_sales_qty, total_stock_qty)
                VALUES (?, ?, ?, ?, ?)
            """, row)

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", f"Monthly summary for {month_input} compiled.")
        self.load_summary(month_input)

    def load_summary(self, month):
        self.monthly_tree.pack_forget()
        self.summary_table.pack(pady=15, fill="x", padx=30)
        for row in self.summary_table.get_children():
            self.summary_table.delete(row)

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT M.month, S.stockist_name, I.item_name, M.total_sales_qty, M.total_stock_qty
            FROM MonthlySummary M
            JOIN StockistMaster S ON M.stockist_id = S.stockist_id
            JOIN ItemMaster I ON M.item_id = I.item_id
            WHERE M.month = ?
        """, (month,))
        
        for index, row in enumerate(cursor.fetchall()):
            tag = 'evenrow' if index % 2 == 0 else 'oddrow'
            self.summary_table.insert('', 'end', values=row, tags=(tag,))
        
        conn.close()

    def show_summary_table(self):
        self.summary_table.pack_forget()
        self.monthly_tree.pack(pady=15, fill="x", padx=30)
        for row in self.monthly_tree.get_children():
            self.monthly_tree.delete(row)
        try:
            data = fetch_monthly_summary_data()  # Should return list of (month, total_sales, total_qty)
            for idx, row in enumerate(data):
                tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
                self.monthly_tree.insert('', 'end', values=row, tags=(tag,))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load monthly summary:\n{str(e)}")

if __name__ == '__main__':
    root = tk.Tk()
    root.title("Monthly Summary")
    root.geometry("850x600")
    app = MonthlySummaryScreen(root, lambda: root.destroy())
    root.mainloop()

# Add this if you use __all__ for exports
__all__ = [
    # ...other exports...
    'fetch_monthly_summary_data',
]