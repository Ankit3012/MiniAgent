"""A calculator that parses arithmetic itself and never runs code."""

import ast
import operator
from decimal import ROUND_FLOOR, Context, Decimal, DecimalException, localcontext

MAX_LENGTH = 300
WORKING_DIGITS = 50
SHOWN_DIGITS = 28

CONSTANTS = {
    "pi": Decimal("3.14159265358979323846264338327950288419716939937510"),
    "e": Decimal("2.71828182845904523536028747135266249775724709369995"),
}


def _modulo(a: Decimal, b: Decimal) -> Decimal:
    return a - b * (a / b).to_integral_value(ROUND_FLOOR)


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: _modulo,
    ast.Pow: operator.pow,
}
FUNCTIONS = {
    "sqrt": (lambda x: x.sqrt(), 1, 1),
    "abs": (abs, 1, 1),
    "min": (min, 2, 20),
    "max": (max, 2, 20),
}


def _evaluate(node: ast.AST, source: str) -> Decimal:
    match node:
        case ast.Constant(value=int() | float()) if not isinstance(node.value, bool):
            # Read the digits as written. Going through float would lose precision.
            return Decimal(ast.get_source_segment(source, node))
        case ast.Name(id=name) if name in CONSTANTS:
            return CONSTANTS[name]
        case ast.UnaryOp(op=ast.USub()):
            return -_evaluate(node.operand, source)
        case ast.UnaryOp(op=ast.UAdd()):
            return _evaluate(node.operand, source)
        case ast.BinOp() if type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](
                _evaluate(node.left, source), _evaluate(node.right, source)
            )
        case ast.Call(func=ast.Name(id=name), keywords=[]) if name in FUNCTIONS:
            function, least, most = FUNCTIONS[name]
            if not least <= len(node.args) <= most:
                raise ValueError(f"{name} got the wrong number of values")
            return function(*(_evaluate(arg, source) for arg in node.args))
    raise ValueError("Use only numbers, + - * / % **, brackets, sqrt, abs, min, max, pi and e")


def _format(value: Decimal) -> str:
    if value == value.to_integral_value() and value.adjusted() < WORKING_DIGITS:
        return f"{value.to_integral_value():f}"
    value = Context(prec=SHOWN_DIGITS).plus(value).normalize()
    return f"{value:f}" if -SHOWN_DIGITS < value.adjusted() < SHOWN_DIGITS else str(value)


def calculate(expression: str) -> str:
    source = expression.strip()
    if not source or len(source) > MAX_LENGTH:
        raise ValueError(f"The expression must have 1 to {MAX_LENGTH} characters")
    try:
        tree = ast.parse(source, mode="eval")
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        raise ValueError("That is not a valid arithmetic expression") from None
    with localcontext(Context(prec=WORKING_DIGITS)):
        try:
            return _format(_evaluate(tree.body, source))
        except ZeroDivisionError:
            raise ValueError("Cannot divide by zero") from None
        except DecimalException:
            raise ValueError("The result is undefined or too large") from None
