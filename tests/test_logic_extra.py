"""Дополнительные unit-тесты для calculator.logic."""

import pytest

from calculator.logic import Calculator


@pytest.fixture
def calc() -> Calculator:
    return Calculator()


# --- Арифметика -------------------------------------------------------------


@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        ("1 + 1", "2"),
        ("3 - 5", "-2"),
        ("6 * 7", "42"),
        ("10 / 4", "2.5"),
        ("7 / 7", "1"),
        ("0 / 5", "0"),
        ("2 + 3 * 4", "14"),
        ("2 * 3 + 4", "10"),
        ("10 - 4 - 3", "3"),  # левая ассоциативность
        ("100 / 10 / 5", "2"),  # левая ассоциативность
        ("2 * (3 + (4 - 1)) / 3", "4"),  # вложенные скобки
        ("((1))", "1"),
    ],
)
def test_arithmetic(calc: Calculator, expr: str, expected: str) -> None:
    assert calc.evaluate(expr) == expected


@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        ("-5", "-5"),
        ("+5", "5"),
        ("--5", "5"),
        ("- -3", "3"),
        ("-(2 + 3)", "-5"),
        ("2 * -3", "-6"),
        ("-0", "0"),  # «минус ноль» не должен отображаться как -0
    ],
)
def test_unary_operators(calc: Calculator, expr: str, expected: str) -> None:
    assert calc.evaluate(expr) == expected


# --- Числа и форматирование -------------------------------------------------


@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        ("0.1 + 0.2", "0.3"),  # погрешность float скрыта форматом .8g
        ("1 / 3", "0.33333333"),
        ("2 / 3", "0.66666667"),
        ("100 / 3", "33.333333"),
        ("1.5 * 2", "3"),  # целый результат без «.0»
        (".5 + .5", "1"),
        ("5.", "5"),
        ("1000000 * 1000000", "1000000000000"),
    ],
)
def test_number_formatting(calc: Calculator, expr: str, expected: str) -> None:
    assert calc.evaluate(expr) == expected


def test_result_is_always_str(calc: Calculator) -> None:
    assert isinstance(calc.evaluate("1 + 1"), str)
    assert isinstance(calc.evaluate("1 / 2"), str)


# --- Пробелы ----------------------------------------------------------------


@pytest.mark.parametrize("expr", ["2+2", "  2+2  ", "2 + 2", "\t2+2\n"])
def test_whitespace_is_ignored(calc: Calculator, expr: str) -> None:
    assert calc.evaluate(expr) == "4"


def test_history_stores_stripped_expression(calc: Calculator) -> None:
    calc.evaluate("   2+2   ")
    assert calc.history == ["2+2 = 4"]


# --- Деление на ноль --------------------------------------------------------


@pytest.mark.parametrize(
    "expr",
    ["1 / 0", "1 / 0.0", "0 / 0", "1 / (2 - 2)", "5 + 3 / (1 - 1)", "-1 / 0"],
)
def test_division_by_zero_variants(calc: Calculator, expr: str) -> None:
    with pytest.raises(ZeroDivisionError):
        calc.evaluate(expr)


def test_division_by_zero_message(calc: Calculator) -> None:
    with pytest.raises(ZeroDivisionError, match="Деление на ноль"):
        calc.evaluate("1 / 0")


def test_zero_division_is_not_wrapped_in_value_error(calc: Calculator) -> None:
    # ZeroDivisionError не должен превращаться в ValueError
    try:
        calc.evaluate("1 / 0")
    except ValueError:
        pytest.fail("ZeroDivisionError был подменён на ValueError")
    except ZeroDivisionError:
        pass


# --- Недопустимые выражения -------------------------------------------------


@pytest.mark.parametrize(
    "bad_expr",
    [
        "2 ** 3",  # возведение в степень не поддерживается
        "5 % 2",
        "7 // 2",
        "2 ** -1",
        "1 < 2",  # сравнения
        "1 if 1 else 2",
        "lambda: 1",
        "abs(-1)",  # вызов функций
        "[1, 2]",
        "(1, 2)",
        "()",
        "x",
        "'a'",
        "'a' * 3",
        "1j",  # комплексные числа
        "True",  # bool — не число
        "False + 1",
        "None",
        "__import__('os').system('echo hi')",
        "open('/etc/passwd')",
        "().__class__",
        "1;2",
        "1 2",
        "(",
        ")",
        "2 +* 3",
        "2 +",
        "* 2",
        "1 +",
    ],
)
def test_unsupported_or_malformed_expression(calc: Calculator, bad_expr: str) -> None:
    with pytest.raises(ValueError, match="Некорректное выражение"):
        calc.evaluate(bad_expr)


@pytest.mark.parametrize("empty", ["", " ", "   ", "\t", "\n"])
def test_empty_expression_message(calc: Calculator, empty: str) -> None:
    with pytest.raises(ValueError, match="Пустое выражение"):
        calc.evaluate(empty)


def test_huge_integer_literal_is_rejected(calc: Calculator) -> None:
    # int -> float вызывает OverflowError, он должен стать ValueError
    with pytest.raises(ValueError):
        calc.evaluate("9" * 400)


def test_deeply_nested_parentheses_are_rejected(calc: Calculator) -> None:
    expr = "(" * 500 + "1" + ")" * 500
    with pytest.raises(ValueError):
        calc.evaluate(expr)


def test_value_error_keeps_original_cause(calc: Calculator) -> None:
    with pytest.raises(ValueError) as info:
        calc.evaluate("1 +")
    assert isinstance(info.value.__cause__, SyntaxError)


# --- История ----------------------------------------------------------------


def test_history_is_empty_initially(calc: Calculator) -> None:
    assert calc.history == []


def test_history_not_updated_on_value_error(calc: Calculator) -> None:
    calc.evaluate("1 + 1")
    with pytest.raises(ValueError):
        calc.evaluate("abc")
    assert calc.history == ["1 + 1 = 2"]


def test_history_not_updated_on_zero_division(calc: Calculator) -> None:
    with pytest.raises(ZeroDivisionError):
        calc.evaluate("1 / 0")
    assert calc.history == []


def test_history_not_updated_on_empty_expression(calc: Calculator) -> None:
    with pytest.raises(ValueError):
        calc.evaluate("")
    assert calc.history == []


def test_history_keeps_order_and_duplicates(calc: Calculator) -> None:
    calc.evaluate("1 + 1")
    calc.evaluate("1 + 1")
    calc.evaluate("3 * 3")
    assert calc.history == ["1 + 1 = 2", "1 + 1 = 2", "3 * 3 = 9"]


def test_history_uses_formatted_result(calc: Calculator) -> None:
    calc.evaluate("1 / 3")
    assert calc.history[-1] == "1 / 3 = 0.33333333"


def test_clear_history_on_empty_history_is_safe(calc: Calculator) -> None:
    calc.clear_history()
    assert calc.history == []


def test_history_works_after_clear(calc: Calculator) -> None:
    calc.evaluate("1 + 1")
    calc.clear_history()
    calc.evaluate("2 + 2")
    assert calc.history == ["2 + 2 = 4"]


def test_history_is_per_instance() -> None:
    first, second = Calculator(), Calculator()
    first.evaluate("1 + 1")
    assert second.history == []


def test_clear_history_keeps_same_list_object(calc: Calculator) -> None:
    ref = calc.history
    calc.evaluate("1 + 1")
    calc.clear_history()
    assert calc.history is ref


# --- Состояние --------------------------------------------------------------


def test_evaluate_is_repeatable(calc: Calculator) -> None:
    assert calc.evaluate("2 * 2") == calc.evaluate("2 * 2") == "4"


def test_calculator_recovers_after_error(calc: Calculator) -> None:
    with pytest.raises(ValueError):
        calc.evaluate("abc")
    assert calc.evaluate("2 + 2") == "4"


# --- Известная проблема: переполнение ---------------------------------------
# Сейчас выражения вроде 1e308 * 10 возвращают "inf"/"nan" вместо ошибки.
# Тесты помечены xfail: после исправления в logic.py они начнут проходить
# (XPASS), и маркер можно будет убрать.


@pytest.mark.xfail(reason="overflow возвращает 'inf' вместо ошибки", strict=False)
@pytest.mark.parametrize("expr", ["1e308 * 10", "1e999", "1e999 - 1e999"])
def test_overflow_should_raise(calc: Calculator, expr: str) -> None:
    with pytest.raises((ValueError, OverflowError)):
        calc.evaluate(expr)
