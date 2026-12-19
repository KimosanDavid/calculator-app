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
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("10 / 0")
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("10 / 0.0")
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("0 / 0")
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("-10 / 0")
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("10 / -0.0")
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("10 / (5 - 5)")
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("2 + 10 / 0")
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
