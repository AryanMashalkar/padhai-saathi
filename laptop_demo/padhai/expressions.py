"""Exact arithmetic for checking the maths in the content pack.

Only numbers, + - * / // %, min() and max() are allowed. Nothing is passed to eval().
"""
import ast
import operator
import re
from fractions import Fraction

_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}
_FUNCTIONS = {"min": min, "max": max}
_TO_ASCII = str.maketrans("०१२३४५६७८९×÷−", "0123456789*/-")
_NUMBER = r"\d+(?:/\d+)?"
_PRINTED_SUM = re.compile(rf"({_NUMBER}(?: [-+*/] {_NUMBER})+) = \?")


def to_ascii(text: str) -> str:
    """Marathi digits and maths signs as plain ones: '७ × ५' becomes '7 * 5'."""
    return text.translate(_TO_ASCII)


def evaluate(expression: str) -> Fraction:
    """Return the exact value, or raise ValueError if the expression is not allowed."""
    if len(expression) > 100:
        raise ValueError("expression is too long")
    try:
        return _value(ast.parse(expression, mode="eval").body)
    except (SyntaxError, ZeroDivisionError) as error:
        raise ValueError(f"bad expression {expression!r}: {error}") from error


def _value(node: ast.AST) -> Fraction:
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return Fraction(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
        return Fraction(_OPERATORS[type(node.op)](_value(node.left), _value(node.right)))
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in _FUNCTIONS
        and len(node.args) >= 2
        and not node.keywords
    ):
        return _FUNCTIONS[node.func.id](_value(arg) for arg in node.args)
    raise ValueError(f"{type(node).__name__} is not allowed in an expression")


def read_number(text: str) -> Fraction:
    """Read an option such as '८५' or '३/४'."""
    plain = to_ascii(text)
    if not re.fullmatch(_NUMBER, plain, re.ASCII):
        raise ValueError(f"{text!r} is not a number")
    try:
        return Fraction(plain)
    except ZeroDivisionError as error:
        raise ValueError(f"{text!r} divides by zero") from error


def printed_sum(prompt: str) -> Fraction | None:
    """Value of a sum printed in the question ('४७ + ३८ = ?'), or None if there is none."""
    match = _PRINTED_SUM.search(to_ascii(prompt))
    return evaluate(match.group(1)) if match else None
