"""Вычисление констант на этапе трансляции."""
import copy
import math

from .errors import ConfigEvalError
from .nodes import Array, Expression, Number, Operator, Reference

SINGLE_RESULT = 1
UNARY = 1
BINARY = 2

OPERATIONS = {
    "+": (BINARY, lambda left, right: left + right),
    "-": (BINARY, lambda left, right: left - right),
    "sqrt": (UNARY, math.sqrt),
}


def evaluate(declarations):
    """Вычисляет объявления по порядку, возвращает словарь констант."""
    constants = {}
    for declaration in declarations:
        if declaration.name in constants:
            raise ConfigEvalError(
                f"константа {declaration.name} уже объявлена"
            )
        constants[declaration.name] = _eval_value(
            declaration.value, constants
        )
    return constants


def _eval_value(node, constants):
    """Превращает узел дерева в число или список."""
    if isinstance(node, Number):
        return node.value
    if isinstance(node, Array):
        return [_eval_value(item, constants) for item in node.items]
    if isinstance(node, Expression):
        return _eval_expression(node, constants)
    raise ConfigEvalError(f"неизвестный узел: {node!r}")


def _eval_expression(expression, constants):
    """Вычисляет постфиксное выражение стековым способом."""
    stack = []
    for item in expression.items:
        _apply_item(item, stack, constants)
    if len(stack) != SINGLE_RESULT:
        raise ConfigEvalError(
            "в выражении должно остаться ровно одно значение, "
            f"а осталось {len(stack)}"
        )
    return stack[0]


def _apply_item(item, stack, constants):
    """Выполняет один элемент выражения над стеком."""
    if isinstance(item, Number):
        stack.append(item.value)
    elif isinstance(item, Reference):
        stack.append(_lookup(item.name, constants))
    elif isinstance(item, Operator):
        _apply_operator(item.symbol, stack)
    else:
        raise ConfigEvalError(f"неизвестный элемент: {item!r}")


def _lookup(name, constants):
    """Возвращает копию значения ранее объявленной константы."""
    if name not in constants:
        raise ConfigEvalError(f"константа {name} не объявлена")
    return copy.deepcopy(constants[name])


def _apply_operator(symbol, stack):
    """Снимает аргументы со стека и кладёт результат операции."""
    arity, function = OPERATIONS[symbol]
    if len(stack) < arity:
        raise ConfigEvalError(
            f"для операции {symbol} не хватает аргументов"
        )
    args = [stack.pop() for _ in range(arity)][::-1]
    if not all(isinstance(arg, float) for arg in args):
        raise ConfigEvalError(
            f"операция {symbol} применима только к числам"
        )
    try:
        result = function(*args)
    except ValueError:
        raise ConfigEvalError(
            f"операция {symbol} не определена для {args}"
        ) from None
    if not math.isfinite(result):
        raise ConfigEvalError(f"результат операции {symbol} слишком велик")
    stack.append(result)
