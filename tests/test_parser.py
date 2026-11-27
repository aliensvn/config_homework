"""Тесты синтаксического разбора."""
import unittest

from confconv.errors import ConfigSyntaxError
from confconv.nodes import (
    Array,
    Declaration,
    Expression,
    Number,
    Operator,
    Reference,
)
from confconv.parser import parse_program


class NumbersTest(unittest.TestCase):
    """Числа вида \\d+\\.\\d*."""

    def test_number_with_fraction(self):
        """Число с дробной частью."""
        self.assertEqual(
            parse_program("3.14 -> PI;"), [Declaration(Number(3.14), "PI")]
        )

    def test_number_with_trailing_dot(self):
        """Число с точкой и без дробной части."""
        self.assertEqual(
            parse_program("5. -> N;"), [Declaration(Number(5.0), "N")]
        )

    def test_integer_is_rejected(self):
        """Целое без точки не является числом языка."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("5 -> N;")

    def test_sign_is_rejected(self):
        """Знак перед числом не допускается."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("-5.0 -> N;")


class NamesTest(unittest.TestCase):
    """Имена [_A-Z][_a-zA-Z0-9]*."""

    def test_valid_names(self):
        """Допустимые имена."""
        for name in ("A", "_x", "Abc_9", "__"):
            with self.subTest(name=name):
                result = parse_program(f"1.0 -> {name};")
                self.assertEqual(result[0].name, name)

    def test_invalid_names(self):
        """Недопустимые имена."""
        for name in ("abc", "9A", "a-b"):
            with self.subTest(name=name):
                with self.assertRaises(ConfigSyntaxError):
                    parse_program(f"1.0 -> {name};")


class ArraysTest(unittest.TestCase):
    """Массивы (list ...)."""

    def test_flat_array(self):
        """Плоский массив чисел."""
        node = parse_program("(list 1.0 2.0) -> A;")[0].value
        self.assertEqual(node, Array((Number(1.0), Number(2.0))))

    def test_empty_array(self):
        """Пустой массив."""
        node = parse_program("(list) -> A;")[0].value
        self.assertEqual(node, Array(()))

    def test_nested_array(self):
        """Вложенные массивы."""
        node = parse_program("(list (list 1.0) (list)) -> A;")[0].value
        self.assertEqual(node, Array((Array((Number(1.0),)), Array(()))))

    def test_unclosed_array(self):
        """Массив без закрывающей скобки."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("(list 1.0 -> A;")

    def test_commas_are_rejected(self):
        """В этом варианте элементы разделяются пробелами."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("(list 1.0, 2.0) -> A;")


class ExpressionsTest(unittest.TestCase):
    """Константные выражения ?{...}."""

    def test_postfix_expression(self):
        """Выражение со ссылкой, числом и операцией."""
        node = parse_program("?{X 1.0 +} -> Y;")[0].value
        expected = Expression(
            (Reference("X"), Number(1.0), Operator("+"))
        )
        self.assertEqual(node, expected)

    def test_all_operators(self):
        """Операции +, - и sqrt."""
        node = parse_program("?{1.0 2.0 + 3.0 - sqrt} -> Y;")[0].value
        symbols = [i.symbol for i in node.items if isinstance(i, Operator)]
        self.assertEqual(symbols, ["+", "-", "sqrt"])

    def test_expression_inside_array(self):
        """Выражение как элемент массива."""
        node = parse_program("(list ?{X}) -> Y;")[0].value
        self.assertEqual(node, Array((Expression((Reference("X"),)),)))

    def test_unknown_operator(self):
        """Неизвестная операция."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("?{1.0 2.0 *} -> Y;")

    def test_empty_expression(self):
        """Пустое выражение."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("?{} -> Y;")

    def test_unclosed_expression(self):
        """Выражение без закрывающей скобки."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("?{1.0 -> Y;")


class DeclarationsAndCommentsTest(unittest.TestCase):
    """Объявления и комментарии."""

    def test_empty_program(self):
        """Пустой текст даёт пустой список."""
        self.assertEqual(parse_program(""), [])

    def test_several_declarations(self):
        """Несколько объявлений идут по порядку."""
        result = parse_program("1.0 -> A; 2.0 -> B;")
        self.assertEqual([d.name for d in result], ["A", "B"])

    def test_missing_semicolon(self):
        """Нет точки с запятой."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("1.0 -> A")

    def test_wrong_arrow_direction(self):
        """Имя должно стоять справа от стрелки."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("A -> 1.0;")

    def test_multiline_comment(self):
        """Многострочный комментарий игнорируется."""
        text = "#[\nкомментарий\nв две строки\n]#\n1.0 -> A;"
        self.assertEqual(len(parse_program(text)), 1)

    def test_comment_inside_array_and_expression(self):
        """Комментарии допустимы внутри конструкций."""
        text = "(list #[a]# 1.0 #[b]# ?{#[c]# X}) -> A;"
        self.assertEqual(len(parse_program(text)[0].value.items), 2)

    def test_comment_hides_syntax(self):
        """Внутри комментария синтаксис не проверяется."""
        self.assertEqual(parse_program("#[ -> ?{ ( ;; ]# "), [])

    def test_unclosed_comment(self):
        """Комментарий без закрытия — синтаксическая ошибка."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("#[ не закрыт\n1.0 -> A;")

    def test_error_reports_position(self):
        """В сообщении есть строка и столбец."""
        with self.assertRaises(ConfigSyntaxError) as context:
            parse_program("1.0 -> A;\n2.0 => B;")
        self.assertIn("строка 2", str(context.exception))


if __name__ == "__main__":
    unittest.main()
