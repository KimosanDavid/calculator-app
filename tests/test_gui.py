"""Unit-тесты для calculator.gui без реального окна Tk.

tk.Button подменяется лёгкой заглушкой, поэтому тесты не требуют дисплея
(работают на CI без xvfb).
"""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock, patch

import pytest

pytest.importorskip("tkinter")

from calculator import gui  # noqa: E402


class FakeButton:
    """Минимальная замена tk.Button."""

    instances: list[FakeButton] = []

    def __init__(self, master: Any = None, **kwargs: Any) -> None:
        self.master = master
        self.options: dict[str, Any] = dict(kwargs)
        self.grid_options: dict[str, Any] = {}
        FakeButton.instances.append(self)

    def grid(self, **kwargs: Any) -> None:
        self.grid_options = kwargs

    def config(self, **kwargs: Any) -> None:
        self.options.update(kwargs)

    def cget(self, key: str) -> Any:
        return self.options[key]

    def invoke(self) -> None:
        self.options["command"]()


@pytest.fixture
def root() -> MagicMock:
    return MagicMock(name="root")


@pytest.fixture
def app(root: MagicMock):
    FakeButton.instances = []
    with patch.object(gui.tk, "Button", FakeButton):
        yield gui.CalculatorApp(root)


def press(app: gui.CalculatorApp, *keys: str) -> None:
    for key in keys:
        app._on_button_click(key)


def find_button(text: str) -> FakeButton:
    # У экрана и строки истории нет command, у настоящих кнопок — есть
    matches = [
        b
        for b in FakeButton.instances
        if "command" in b.options and b.options.get("text") == text
    ]
    assert matches, f"Кнопка {text!r} не найдена"
    return matches[0]


# --- Инициализация ----------------------------------------------------------


def test_window_title(app: gui.CalculatorApp, root: MagicMock) -> None:
    root.title.assert_called_once_with("Калькулятор")


def test_initial_state(app: gui.CalculatorApp) -> None:
    assert app.current_expr == ""
    assert app.display_btn.cget("text") == "0"
    assert app.history_btn.cget("text") == "История: пусто"


def test_all_buttons_are_created(app: gui.CalculatorApp) -> None:
    expected = set("0123456789") | set("+-*/.=C()") | {"Копия"}
    created = {
        b.options["text"]
        for b in FakeButton.instances
        if b is not app.display_btn and b is not app.history_btn
    }
    assert created == expected
    assert len(FakeButton.instances) == 20 + 2  # 20 кнопок + экран + история


def test_buttons_have_unique_grid_positions(app: gui.CalculatorApp) -> None:
    positions = [
        (b.grid_options["row"], b.grid_options["column"])
        for b in FakeButton.instances
        if b is not app.display_btn and b is not app.history_btn
    ]
    assert len(positions) == len(set(positions))


@pytest.mark.parametrize("text", list("0123456789+-*/.()"))
def test_button_command_is_bound_to_its_own_value(
    app: gui.CalculatorApp, text: str
) -> None:
    # Проверяем, что lambda не «схлопнулась» на последнее значение цикла
    find_button(text).invoke()
    assert app.current_expr == text


# --- Ввод -------------------------------------------------------------------


def test_typing_builds_expression_and_updates_display(
    app: gui.CalculatorApp,
) -> None:
    press(app, "2", "+", "3")
    assert app.current_expr == "2+3"
    assert app.display_btn.cget("text") == "2+3"


def test_clear_resets_expression_and_display(app: gui.CalculatorApp) -> None:
    press(app, "2", "+", "3", "C")
    assert app.current_expr == ""
    assert app.display_btn.cget("text") == "0"


def test_clear_on_empty_state_is_safe(app: gui.CalculatorApp) -> None:
    press(app, "C")
    assert app.current_expr == ""
    assert app.display_btn.cget("text") == "0"


def test_clear_does_not_erase_history_label(app: gui.CalculatorApp) -> None:
    press(app, "1", "+", "1", "=", "C")
    assert app.history_btn.cget("text") == "История: 1+1 = 2"


# --- Вычисление -------------------------------------------------------------


def test_equals_shows_result_and_history(app: gui.CalculatorApp) -> None:
    press(app, "2", "+", "3", "*", "4", "=")
    assert app.display_btn.cget("text") == "14"
    assert app.history_btn.cget("text") == "История: 2+3*4 = 14"
    assert app.calc.history == ["2+3*4 = 14"]


def test_result_becomes_current_expression(app: gui.CalculatorApp) -> None:
    press(app, "2", "+", "3", "=")
    assert app.current_expr == "5"


def test_can_continue_calculation_with_result(app: gui.CalculatorApp) -> None:
    press(app, "2", "+", "3", "=", "*", "4", "=")
    assert app.display_btn.cget("text") == "20"
    assert app.calc.history == ["2+3 = 5", "5*4 = 20"]


def test_equals_with_empty_expression_does_nothing(app: gui.CalculatorApp) -> None:
    with patch.object(gui, "messagebox") as mb:
        press(app, "=")
    mb.showerror.assert_not_called()
    assert app.display_btn.cget("text") == "0"
    assert app.calc.history == []


def test_equals_button_is_wired_to_calculate(app: gui.CalculatorApp) -> None:
    press(app, "6", "*", "7")
    find_button("=").invoke()
    assert app.display_btn.cget("text") == "42"


def test_history_label_shows_latest_entry(app: gui.CalculatorApp) -> None:
    press(app, "1", "+", "1", "=", "C", "3", "*", "3", "=")
    assert app.history_btn.cget("text") == "История: 3*3 = 9"


# --- Ошибки -----------------------------------------------------------------


def test_division_by_zero_shows_error_dialog(app: gui.CalculatorApp) -> None:
    with patch.object(gui, "messagebox") as mb:
        press(app, "1", "/", "0", "=")
    mb.showerror.assert_called_once_with("Ошибка", "Деление на ноль")


def test_invalid_expression_shows_error_dialog(app: gui.CalculatorApp) -> None:
    with patch.object(gui, "messagebox") as mb:
        press(app, "2", "+", "=")
    mb.showerror.assert_called_once_with("Ошибка", "Некорректное выражение")


def test_error_keeps_expression_and_history(app: gui.CalculatorApp) -> None:
    with patch.object(gui, "messagebox"):
        press(app, "2", "+", "=")
    assert app.current_expr == "2+"
    assert app.display_btn.cget("text") == "2+"
    assert app.history_btn.cget("text") == "История: пусто"
    assert app.calc.history == []


def test_can_fix_expression_after_error(app: gui.CalculatorApp) -> None:
    with patch.object(gui, "messagebox"):
        press(app, "2", "+", "=")
    press(app, "2", "=")
    assert app.display_btn.cget("text") == "4"


# --- Буфер обмена -----------------------------------------------------------


def test_copy_puts_result_to_clipboard(app: gui.CalculatorApp, root: MagicMock) -> None:
    press(app, "2", "+", "3", "=", "Копия")
    root.clipboard_clear.assert_called_once_with()
    root.clipboard_append.assert_called_once_with("5")


def test_copy_does_nothing_when_display_is_zero(
    app: gui.CalculatorApp, root: MagicMock
) -> None:
    press(app, "Копия")
    root.clipboard_clear.assert_not_called()
    root.clipboard_append.assert_not_called()


def test_copy_after_clear_does_nothing(app: gui.CalculatorApp, root: MagicMock) -> None:
    press(app, "5", "C", "Копия")
    root.clipboard_clear.assert_not_called()


def test_copy_button_does_not_change_expression(app: gui.CalculatorApp) -> None:
    press(app, "7", "Копия")
    assert app.current_expr == "7"
    assert app.display_btn.cget("text") == "7"


def test_copy_button_is_wired(app: gui.CalculatorApp, root: MagicMock) -> None:
    press(app, "9")
    find_button("Копия").invoke()
    root.clipboard_append.assert_called_once_with("9")


# --- run_app ----------------------------------------------------------------


def test_run_app_creates_window_and_starts_mainloop() -> None:
    with (
        patch.object(gui.tk, "Tk") as tk_cls,
        patch.object(gui, "CalculatorApp") as app_cls,
    ):
        gui.run_app()
    tk_cls.assert_called_once_with()
    app_cls.assert_called_once_with(tk_cls.return_value)
    tk_cls.return_value.mainloop.assert_called_once_with()
