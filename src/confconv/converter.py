"""Полный путь трансляции: текст конфигурации -> текст YAML."""
from .emitter import to_yaml
from .evaluator import evaluate
from .parser import parse_program


def convert(text):
    """Разбирает, вычисляет константы и возвращает YAML."""
    return to_yaml(evaluate(parse_program(text)))
