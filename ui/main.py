import tkinter as tk
from ui.transactions import TransactionEntryScreen
from ui.monthly_summary import MonthlySummaryScreen
from ui.reports import ReportScreen

class MainScreen:
    def __init__(self, root):
        self.root = root
        self.current_screen = None
        self.show_menu()

    def clear_screen(self):
        if self.current_screen:
            for widget in self.root.winfo_children():
                widget.destroy()
            self.current_screen = None

    def show_menu(self):
        self.clear_screen()
        frame = tk.Frame(self.root)
        frame.pack(fill="both", expand=True)
        tk.Button(frame, text="Transactions", command=self.show_transactions).pack(pady=10)
        tk.Button(frame, text="Monthly Summary", command=self.show_monthly_summary).pack(pady=10)
        tk.Button(frame, text="Reports", command=self.show_reports).pack(pady=10)
        self.current_screen = frame

    def show_transactions(self):
        self.clear_screen()
        self.current_screen = TransactionEntryScreen(self.root, self.show_menu)

    def show_monthly_summary(self):
        self.clear_screen()
        self.current_screen = MonthlySummaryScreen(self.root, self.show_menu)

    def show_reports(self):
        self.clear_screen()
        self.current_screen = ReportScreen(self.root, self.show_menu)

if __name__ == '__main__':
    root = tk.Tk()
    root.geometry("900x700")
    root.title("Secondary Sales App")
    MainScreen(root)
    root.mainloop()