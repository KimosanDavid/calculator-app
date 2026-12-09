import ast
import operator

_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


class Calculator:
    def __init__(self) -> None:
        self.history: list[str] = []

    def evaluate(self, expression: str) -> str:
        expr = expression.strip()
        if not expr:
            raise ValueError("Пустое выражение")

        try:
            tree = ast.parse(expr, mode="eval")
            result = self._eval_node(tree.body)
        except ZeroDivisionError:
            raise
        except Exception as exc:
            raise ValueError("Некорректное выражение") from exc

        formatted = str(int(result)) if result.is_integer() else f"{result:.8g}"
        self.history.append(f"{expr} = {formatted}")
        return formatted

    def clear_history(self) -> None:
        self.history.clear()

    def _eval_node(self, node: ast.AST) -> float:
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, (int, float))
            and not isinstance(node.value, bool)
        ):
            return float(node.value)

        if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            if isinstance(node.op, ast.Div) and right == 0:
                raise ZeroDivisionError("Деление на ноль")
            return float(_OPERATORS[type(node.op)](left, right))

        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATORS:
            return float(_OPERATORS[type(node.op)](self._eval_node(node.operand)))

        raise ValueError("Недопустимая операция")
