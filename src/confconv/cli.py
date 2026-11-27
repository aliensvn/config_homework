"""Интерфейс командной строки."""
import argparse
import sys

from .converter import convert
from .errors import ConfigError

EXIT_OK = 0
EXIT_FAIL = 1


def build_arg_parser():
    """Создаёт разбор аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="confconv",
        description="Учебный конфигурационный язык (вариант 22) -> YAML. "
        "Входной текст читается из стандартного ввода.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="путь к выходному файлу YAML",
    )
    return parser


def main(argv=None):
    """Точка входа. Возвращает код завершения."""
    args = build_arg_parser().parse_args(argv)
    text = sys.stdin.buffer.read().decode("utf-8-sig")
    try:
        result = convert(text)
        with open(args.output, "w", encoding="utf-8", newline="\n") as out:
            out.write(result)
    except ConfigError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_FAIL
    except OSError as error:
        print(f"Ошибка записи файла: {error}", file=sys.stderr)
        return EXIT_FAIL
    return EXIT_OK
