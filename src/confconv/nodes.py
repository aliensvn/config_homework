"""Узлы синтаксического дерева учебного конфигурационного языка."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Number:
    """Числовой литерал."""

    value: float


@dataclass(frozen=True)
class Reference:
    """Ссылка на константу внутри константного выражения."""

    name: str


@dataclass(frozen=True)
class Operator:
    """Операция или функция постфиксного выражения."""

    symbol: str


@dataclass(frozen=True)
class Expression:
    """Константное выражение ?{...} в постфиксной форме."""

    items: tuple


@dataclass(frozen=True)
class Array:
    """Массив (list ...)."""

    items: tuple


@dataclass(frozen=True)
class Declaration:
    """Объявление константы: значение -> имя;"""

    value: object
    name: str
