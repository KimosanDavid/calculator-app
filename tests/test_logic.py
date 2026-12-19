import pytest

from calculator.logic import Calculator


def test_basic_operations() -> None:
    calc = Calculator()
    assert calc.evaluate("2 + 3 * 4") == "14"
    assert calc.evaluate("(2 + 3) * 4") == "20"
    assert calc.evaluate("5 / 2") == "2.5"
    assert calc.evaluate("-5 + 10") == "5"
    assert calc.evaluate("(1000000 + 1000000) * 2") == "4000000"
    assert calc.evaluate("1000000 * 1000000 + 1") == "1000000000001"
    assert calc.evaluate("1000000.5 + 1000000.5") == "2000001"
    assert calc.evaluate("0.000001 * 1000000") == "1"
    assert calc.evaluate("123456.789 + 987654.321") == "1111111.1"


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
