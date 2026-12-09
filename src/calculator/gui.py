import tkinter as tk
from tkinter import messagebox

from calculator.logic import Calculator


class CalculatorApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Калькулятор")
        self.calc = Calculator()
        self.current_expr = ""

        # Экран делаем через плоскую кнопку Button — на Mac это работает идеально
        self.display_btn = tk.Button(
            root,
            text="0",
            font=("Arial", 22, "bold"),
            anchor="e",
            relief="flat",
            state="normal",
        )
        self.display_btn.grid(
            row=0, column=0, columnspan=4, sticky="nsew", padx=8, pady=8
        )

        buttons = [
            ("7", 1, 0),
            ("8", 1, 1),
            ("9", 1, 2),
            ("/", 1, 3),
            ("4", 2, 0),
            ("5", 2, 1),
            ("6", 2, 2),
            ("*", 2, 3),
            ("1", 3, 0),
            ("2", 3, 1),
            ("3", 3, 2),
            ("-", 3, 3),
            ("0", 4, 0),
            (".", 4, 1),
            ("=", 4, 2),
            ("+", 4, 3),
            ("C", 5, 0),
            ("(", 5, 1),
            (")", 5, 2),
            ("Копия", 5, 3),
        ]

        for text, r, c in buttons:
            btn = tk.Button(
                root,
                text=text,
                font=("Arial", 14),
                width=4,
                height=2,
                command=lambda val=text: self._on_button_click(val),
            )
            btn.grid(row=r, column=c, padx=3, pady=3, sticky="nsew")

        # Кнопка для отображения последней записи истории
        self.history_btn = tk.Button(
            root,
            text="История: пусто",
            font=("Arial", 11),
            anchor="w",
            relief="flat",
        )
        self.history_btn.grid(
            row=6, column=0, columnspan=4, sticky="nsew", padx=8, pady=(4, 8)
        )

    def _on_button_click(self, value: str) -> None:
        if value == "=":
            self._calculate()
        elif value == "C":
            self.current_expr = ""
            self.display_btn.config(text="0")
        elif value == "Копия":
            self._copy_to_clipboard()
        else:
            self.current_expr += value
            self.display_btn.config(text=self.current_expr)

    def _calculate(self) -> None:
        if not self.current_expr:
            return
        try:
            res = self.calc.evaluate(self.current_expr)
            self.display_btn.config(text=res)
            self.history_btn.config(text=f"История: {self.calc.history[-1]}")
            self.current_expr = res
        except Exception as exc:
            messagebox.showerror("Ошибка", str(exc))

    def _copy_to_clipboard(self) -> None:
        text = self.display_btn.cget("text")
        if text and text != "0":
            self.root.clipboard_clear()
            self.root.clipboard_append(text)


def run_app() -> None:
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()
