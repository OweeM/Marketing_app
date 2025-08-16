# secondary_sales_app/main.py

import tkinter as tk
from ui import MainScreen
from data.database import initialize_database

if __name__ == '__main__':
    initialize_database()

    root = tk.Tk()
    root.title("Secondary Sales App")
    root.geometry("1000x700")

    app = MainScreen(root)
    root.mainloop()
