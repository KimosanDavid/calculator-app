import pytest

from calculator.logic import Calculator


def test_basic_operations() -> None:
    calc = Calculator()
    assert calc.evaluate("2 + 3 * 4") == "14"
    assert calc.evaluate("(2 + 3) * 4") == "20"
    assert calc.evaluate("5 / 2") == "2.5"
    assert calc.evaluate("-5 + 10") == "5"


def test_division_by_zero() -> None:
    calc = Calculator()

    # Базовое деление на целое и дробное (float) значение
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("10 / 0")
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("10 / 0.0")

    # Ноль на ноль и отрицательные числа
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("0 / 0")
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("-10 / 0")
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("10 / -0.0")

    # Деление на выражение, результат которого равен нулю (если поддерживаются скобки)
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("10 / (5 - 5)")

    # Деление на ноль внутри составного выражения
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("2 + 10 / 0")

    # Целочисленное деление и остаток от деления (удалите, если калькулятор их не поддерживает)
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("10 // 0")
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("10 % 0")


@pytest.mark.parametrize(
    "bad_expr",
    ["", "   ", "2 +", "abc", "__import__('os')"],
)
def test_invalid_expressions(bad_expr: str) -> None:
    calc = Calculator()
    with pytest.raises(ValueError):
        calc.evaluate(bad_expr)


def test_history() -> None:
    calc = Calculator()
    calc.evaluate("1 + 1")
    calc.evaluate("2 * 3")
    assert calc.history == ["1 + 1 = 2", "2 * 3 = 6"]

    calc.clear_history()
    assert calc.history == []
