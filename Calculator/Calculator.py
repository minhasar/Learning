import tkinter as tk
from tkinter import ttk

class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Python Calculator")
        self.geometry("360x520")
        self.resizable(False, False)
        self.configure(bg="#1e1e1e")

        self.expression = ""

        self.create_display()
        self.create_buttons()
        self.bind_keys()

    def create_display(self):
        self.display_var = tk.StringVar()

        display = tk.Entry(
            self,
            textvariable=self.display_var,
            font=("Segoe UI", 24),
            justify="right",
            bd=0,
            bg="#2d2d2d",
            fg="white",
            insertbackground="white"
        )
        display.pack(fill="both", ipady=20, padx=10, pady=(15, 10))

    def create_buttons(self):
        button_frame = tk.Frame(self, bg="#1e1e1e")
        button_frame.pack(expand=True, fill="both", padx=10, pady=10)

        buttons = [
            ("C", 0, 0), ("⌫", 0, 1), ("%", 0, 2), ("/", 0, 3),
            ("7", 1, 0), ("8", 1, 1), ("9", 1, 2), ("*", 1, 3),
            ("4", 2, 0), ("5", 2, 1), ("6", 2, 2), ("-", 2, 3),
            ("1", 3, 0), ("2", 3, 1), ("3", 3, 2), ("+", 3, 3),
            ("0", 4, 0), (".", 4, 1), ("=", 4, 2, 2)
        ]

        for btn in buttons:
            text = btn[0]
            row = btn[1]
            col = btn[2]
            colspan = btn[3] if len(btn) == 4 else 1

            self.create_button(
                button_frame,
                text,
                row,
                col,
                colspan
            )

        for i in range(5):
            button_frame.rowconfigure(i, weight=1)
        for i in range(4):
            button_frame.columnconfigure(i, weight=1)

    def create_button(self, parent, text, row, col, colspan):
        bg_color = "#3a3a3a"
        fg_color = "white"

        if text in {"+", "-", "*", "/", "="}:
            bg_color = "#ff9500"
        elif text in {"C", "⌫", "%"}:
            bg_color = "#5c5c5c"

        btn = tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 16),
            bg=bg_color,
            fg=fg_color,
            bd=0,
            activebackground="#6a6a6a",
            activeforeground="white",
            command=lambda t=text: self.on_button_click(t)
        )

        btn.grid(
            row=row,
            column=col,
            columnspan=colspan,
            sticky="nsew",
            padx=5,
            pady=5
        )

    def on_button_click(self, char):
        if char == "C":
            self.expression = ""
        elif char == "⌫":
            self.expression = self.expression[:-1]
        elif char == "=":
            self.calculate()
            return
        else:
            self.expression += char

        self.display_var.set(self.expression)

    def calculate(self):
        try:
            result = eval(self.expression)
            self.expression = str(result)
        except Exception:
            self.expression = "Error"
        self.display_var.set(self.expression)

    def bind_keys(self):
        self.bind("<Return>", lambda e: self.calculate())
        self.bind("<BackSpace>", lambda e: self.backspace())
        self.bind("<Escape>", lambda e: self.clear())
        self.bind("<Key>", self.key_input)

    def key_input(self, event):
        if event.char in "0123456789+-*/.%":
            self.expression += event.char
            self.display_var.set(self.expression)

    def backspace(self):
        self.expression = self.expression[:-1]
        self.display_var.set(self.expression)

    def clear(self):
        self.expression = ""
        self.display_var.set(self.expression)


if __name__ == "__main__":
    app = Calculator()
    app.mainloop()
