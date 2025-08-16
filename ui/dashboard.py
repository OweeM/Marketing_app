# secondary_sales_app/ui/dashboard.py

import ttkbootstrap as tb
from ttkbootstrap.constants import *
from ttkbootstrap import Style
from ui.masters import ItemMasterScreen, RateMasterScreen, StockistMasterScreen
from ui.transactions import TransactionEntryScreen
from ui.reports import ReportScreen
from ui.monthly_summary import MonthlySummaryScreen
from data.database import initialize_database

initialize_database()

class Dashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Secondary Sales Dashboard")
        self.root.geometry("600x500")

        self.frame = tb.Frame(self.root, padding=20)
        self.frame.pack(fill='both', expand=True)

        title = tb.Label(self.frame, text="📊 Secondary Sales Dashboard", font=("Helvetica", 24, "bold"), bootstyle="primary")
        title.pack(pady=(10, 30))

        self.create_button_group()

    def create_button_group(self):
        button_frame = tb.Frame(self.frame)
        button_frame.pack(pady=10)

        # Button styling using ttkbootstrap
        buttons = [
            ("🗂️ Item Master", self.open_item_master),
            ("📦 Rate Master", self.open_rate_master),
            ("🏪 Stockist Master", self.open_stockist_master),
            ("🧾 Transactions", self.open_transactions),
            ("📈 Reports", self.open_reports),
            ("🗓️ Monthly Summary", self.open_monthly_summary)
        ]

        for text, command in buttons:
            btn = tb.Button(button_frame, text=text, command=command, width=25, bootstyle="success-outline")
            btn.pack(pady=8)

    def clear_screen(self):
        for widget in self.frame.winfo_children():
            widget.destroy()

    def open_item_master(self):
        self.clear_screen()
        ItemMasterScreen(self.frame, self.back_to_dashboard)

    def open_rate_master(self):
        self.clear_screen()
        RateMasterScreen(self.frame, self.back_to_dashboard)

    def open_stockist_master(self):
        self.clear_screen()
        StockistMasterScreen(self.frame, self.back_to_dashboard)

    def open_transactions(self):
        self.clear_screen()
        TransactionEntryScreen(self.frame, self.back_to_dashboard)

    def open_reports(self):
        self.clear_screen()
        ReportScreen(self.frame, self.back_to_dashboard)

    def open_monthly_summary(self):
        self.clear_screen()
        MonthlySummaryScreen(self.frame, self.back_to_dashboard)

    def back_to_dashboard(self):
        self.clear_screen()
        self.__init__(self.root)

if __name__ == '__main__':
    root = tb.Window(themename="cosmo")  # try "darkly", "superhero", etc. for dark modes
    app = Dashboard(root)
    root.mainloop()
