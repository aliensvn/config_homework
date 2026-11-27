"""Запись вычисленных констант в формат YAML."""
from decimal import Decimal


def format_number(value):
    """Записывает число так, чтобы YAML понял его как float."""
    text = repr(value)
    if "e" in text or "E" in text:
        text = format(Decimal(text), "f")
    if "." not in text:
        text += ".0"
    return text


def format_value(value):
    """Записывает число или (вложенный) массив в одну строку."""
    if isinstance(value, list):
        inner = ", ".join(format_value(item) for item in value)
        return f"[{inner}]"
    return format_number(value)


def to_yaml(constants):
    """Превращает словарь констант в текст YAML."""
    if not constants:
        return "{}\n"
    lines = [f"{name}: {format_value(value)}"
             for name, value in constants.items()]
    return "\n".join(lines) + "\n"
