from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from data.database import get_connection, fetch_reports_data, fetch_monthly_summary_data  # Ensure fetch_reports_data and fetch_monthly_summary_data exist

class ReportScreen:
    def __init__(self, parent, back_callback):
        self.parent = parent
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        ttk.Label(self.parent, text="📑 Reports", font=("Segoe UI", 18, "bold")).pack(pady=(20, 10))

        control = ttk.Frame(self.parent)
        control.pack(pady=10)

        self.from_month_var = tk.StringVar()
        self.to_month_var = tk.StringVar()

        ttk.Label(control, text="From (YYYY-MM):").grid(row=0, column=0, padx=5, pady=5)
        ttk.Entry(control, textvariable=self.from_month_var, width=10).grid(row=0, column=1, padx=5)

        ttk.Label(control, text="To (YYYY-MM):").grid(row=0, column=2, padx=5, pady=5)
        ttk.Entry(control, textvariable=self.to_month_var, width=10).grid(row=0, column=3, padx=5)

        # Action Buttons
        ttk.Button(control, text="📊 Total Report", command=self.show_total_report).grid(row=0, column=4, padx=5)
        ttk.Button(control, text="📈 Growth Report", command=self.show_growth_report).grid(row=0, column=5, padx=5)
        ttk.Button(control, text="💼 Contribution", command=self.show_contribution_report).grid(row=0, column=6, padx=5)
        ttk.Button(control, text="📋 Stockist Report", command=self.show_stockist_report).grid(row=0, column=7, padx=5)

        # Table setup
        columns = []
        self.report_table = ttk.Treeview(self.parent, columns=columns, show='headings')
        self.report_table.pack(padx=30, pady=15, fill='x')

        # Add row styling
        style = ttk.Style()
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        self.report_table.tag_configure('oddrow', background='#f9f9f9')
        self.report_table.tag_configure('evenrow', background='#e6f0ff')

        ttk.Button(self.parent, text="← Back", command=self.back_callback).pack(pady=(5, 15))

    def reset_table(self, columns):
        self.report_table.delete(*self.report_table.get_children())
        self.report_table['columns'] = columns
        for col in columns:
            self.report_table.heading(col, text=col)
            self.report_table.column(col, anchor="center", stretch=True)

    def show_total_report(self):
        from_month = self.from_month_var.get().strip()
        to_month = self.to_month_var.get().strip()

        if not from_month or not to_month:
            messagebox.showwarning("Input Error", "Enter both 'From' and 'To' months.")
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT I.item_name, SUM(M.total_sales_qty), SUM(M.total_stock_qty)
            FROM MonthlySummary M
            JOIN ItemMaster I ON M.item_id = I.item_id
            WHERE M.month BETWEEN ? AND ?
            GROUP BY I.item_name
        """, (from_month, to_month))
        rows = cursor.fetchall()
        conn.close()

        self.reset_table(["Item", "Total Sales", "Total Stock"])
        for idx, row in enumerate(rows):
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.report_table.insert('', 'end', values=row, tags=(tag,))

    def show_growth_report(self):
        from_month = self.from_month_var.get().strip()
        to_month = self.to_month_var.get().strip()

        if not from_month or not to_month:
            messagebox.showwarning("Input Error", "Enter both 'From' and 'To' months.")
            return

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT I.item_name,
                COALESCE(SUM(CASE WHEN M.month = ? THEN M.total_sales_qty END), 0) AS start_qty,
                COALESCE(SUM(CASE WHEN M.month = ? THEN M.total_sales_qty END), 0) AS end_qty
            FROM MonthlySummary M
            JOIN ItemMaster I ON M.item_id = I.item_id
            WHERE M.month IN (?, ?)
            GROUP BY I.item_name
        """, (from_month, to_month, from_month, to_month))
        rows = cursor.fetchall()
        conn.close()

        self.reset_table(["Item", "Start Month", "End Month", "Growth %"])
        for idx, (item, start, end) in enumerate(rows):
            if start:
                growth = ((end - start) / start) * 100
            else:
                growth = 100.0 if end else 0.0
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.report_table.insert('', 'end', values=(item, start, end, f"{growth:.2f}%"), tags=(tag,))

    def show_contribution_report(self):
        from_month = self.from_month_var.get().strip()
        to_month = self.to_month_var.get().strip()

        if not from_month or not to_month:
            messagebox.showwarning("Input Error", "Enter both 'From' and 'To' months.")
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT I.item_name, SUM(M.total_sales_qty)
            FROM MonthlySummary M
            JOIN ItemMaster I ON M.item_id = I.item_id
            WHERE M.month BETWEEN ? AND ?
            GROUP BY I.item_name
        """, (from_month, to_month))
        data = cursor.fetchall()
        conn.close()

        total_sales = sum([qty for _, qty in data])

        self.reset_table(["Item", "Sales", "Contribution %"])
        for idx, (item, qty) in enumerate(data):
            contribution = (qty / total_sales * 100) if total_sales else 0.0
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.report_table.insert('', 'end', values=(item, qty, f"{contribution:.2f}%"), tags=(tag,))

    def show_stockist_report(self):
        try:
            data = fetch_reports_data()  # Should return list of tuples/lists
            self.reset_table(['Stockist', 'Item', 'Quantity', 'Rate', 'Amount'])
            for idx, row in enumerate(data):
                tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
                self.report_table.insert('', 'end', values=row, tags=(tag,))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load reports data:\n{str(e)}")

    def get_previous_month(self, month):
        if not month:
            return None
        dt = datetime.strptime(month + "-01", "%Y-%m-%d")
        prev = dt.replace(day=1, month=dt.month - 1 if dt.month > 1 else 12,
                          year=dt.year if dt.month > 1 else dt.year - 1)
        return prev.strftime("%Y-%m")

__all__ = [
    'fetch_monthly_summary_data',
]

if __name__ == '__main__':
    root = tk.Tk()
    root.title("Reports")
    root.geometry("850x600")
    app = ReportScreen(root, lambda: root.destroy())
    root.mainloop()
