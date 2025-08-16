from tkinter import ttk
from .masters import ItemMasterScreen, RateMasterScreen, StockistMasterScreen
from .monthly_summary import MonthlySummaryScreen
from .reports import ReportScreen
from .transactions import TransactionEntryScreen

class MainScreen:
    def __init__(self, parent):
        self.frame = ttk.Frame(parent)
        self.frame.pack()

        # Item Master button (assumed to be above)
        btn_item_master = ttk.Button(self.frame, text="Item Master", command=self.open_item_master)
        btn_item_master.pack(pady=10)

        # Rate Master button
        btn_rate_master = ttk.Button(self.frame, text="Rate Master", command=self.open_rate_master)
        btn_rate_master.pack(pady=10)

        # Stockist Master button
        btn_stockist_master = ttk.Button(self.frame, text="Stockist Master", command=self.open_stockist_master)
        btn_stockist_master.pack(pady=10)

        btn_txn = ttk.Button(self.frame, text="Transaction Entry", command=self.open_transaction_screen)
        btn_txn.pack(pady=10)

        btn_summary = ttk.Button(self.frame, text="Monthly Summary", command=self.open_summary_screen)
        btn_summary.pack(pady=10)

        btn_report = ttk.Button(self.frame, text="Reports", command=self.open_report_screen)
        btn_report.pack(pady=10)


    def open_transaction_screen(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        TransactionEntryScreen(self.frame, self.back_to_dashboard)

    def open_summary_screen(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        MonthlySummaryScreen(self.frame, self.back_to_dashboard)


    def open_item_master(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        ItemMasterScreen(self.frame, self.back_to_dashboard)

    def open_rate_master(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        RateMasterScreen(self.frame, self.back_to_dashboard)

    def open_stockist_master(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        StockistMasterScreen(self.frame, self.back_to_dashboard)

    def back_to_dashboard(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        self.__init__(self.frame)

    def open_report_screen(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        ReportScreen(self.frame, self.back_to_dashboard)

