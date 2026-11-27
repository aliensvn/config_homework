"""Синтаксический разбор учебного языка (на основе pyparsing)."""
import pyparsing as pp

from .errors import ConfigSyntaxError
from .nodes import (
    Array,
    Declaration,
    Expression,
    Number,
    Operator,
    Reference,
)

COMMENT_PATTERN = r"#\[[\s\S]*?\]#"
NUMBER_PATTERN = r"\d+\.\d*"
NAME_PATTERN = r"[_A-Z][_a-zA-Z0-9]*"


def _build_terminals():
    """Создаёт числа, ссылки на константы и операции."""
    number = pp.Regex(NUMBER_PATTERN).set_name("число вида 1.0")
    number.set_parse_action(lambda toks: Number(float(toks[0])))
    reference = pp.Regex(NAME_PATTERN).set_name("имя константы")
    reference.set_parse_action(lambda toks: Reference(toks[0]))
    operator = pp.Literal("+") | pp.Literal("-") | pp.Keyword("sqrt")
    operator.set_name("операция + - sqrt")
    operator.set_parse_action(lambda toks: Operator(toks[0]))
    return number, reference, operator


def _build_grammar():
    """Собирает грамматику всей программы."""
    number, reference, operator = _build_terminals()
    expression = (
        pp.Suppress("?{")
        - pp.Group(pp.OneOrMore(number | reference | operator))
        - pp.Suppress("}")
    )
    expression.set_parse_action(lambda toks: Expression(tuple(toks[0])))
    value = pp.Forward()
    array = (
        pp.Suppress("(")
        - pp.Suppress(pp.Keyword("list"))
        - pp.Group(pp.ZeroOrMore(value))
        - pp.Suppress(")")
    )
    array.set_parse_action(lambda toks: Array(tuple(toks[0])))
    value <<= array | expression | number
    name = pp.Regex(NAME_PATTERN).set_name("имя константы")
    declaration = value - pp.Suppress("->") - name - pp.Suppress(";")
    declaration.set_parse_action(lambda t: Declaration(t[0], t[1]))
    end = pp.StringEnd().set_name("объявление «значение -> ИМЯ;» или конец")
    program = pp.ZeroOrMore(declaration) + end
    program.ignore(pp.Regex(COMMENT_PATTERN))
    return program


_GRAMMAR = _build_grammar()


def parse_program(text):
    """Разбирает текст и возвращает список объявлений констант."""
    try:
        result = _GRAMMAR.parse_string(text, parse_all=True)
    except pp.ParseBaseException as error:
        message = (
            f"синтаксическая ошибка (строка {error.lineno}, "
            f"столбец {error.col}): {error.msg}"
        )
        raise ConfigSyntaxError(message) from None
    return list(result)
