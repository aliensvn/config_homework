"""Тесты вычисления констант."""
import unittest

from confconv.errors import ConfigEvalError
from confconv.evaluator import evaluate
from confconv.parser import parse_program


def run(text):
    """Разбирает и вычисляет текст конфигурации."""
    return evaluate(parse_program(text))


class EvaluatorTest(unittest.TestCase):
    """Вычисление значений и констант."""

    def test_plain_values(self):
        """Числа и массивы остаются как есть."""
        result = run("1.5 -> A; (list 1.0 (list 2.0)) -> B;")
        self.assertEqual(result, {"A": 1.5, "B": [1.0, [2.0]]})

    def test_addition(self):
        """Сложение."""
        self.assertEqual(run("?{1.0 2.5 +} -> A;"), {"A": 3.5})

    def test_subtraction_order(self):
        """В постфиксной записи a b - означает a - b."""
        self.assertEqual(run("?{5.0 2.0 -} -> A;"), {"A": 3.0})

    def test_sqrt(self):
        """Квадратный корень."""
        self.assertEqual(run("?{16.0 sqrt} -> A;"), {"A": 4.0})

    def test_chained_operations(self):
        """Цепочка операций в одном выражении."""
        result = run("?{1.0 2.0 + 6.0 - 4.0 +} -> A;")
        self.assertEqual(result, {"A": 1.0})

    def test_reference_to_constant(self):
        """Ссылка на ранее объявленную константу."""
        result = run("2.0 -> X; ?{X 1.0 +} -> Y;")
        self.assertEqual(result["Y"], 3.0)

    def test_reference_to_array(self):
        """Выражение из одной ссылки возвращает массив."""
        result = run("(list 1.0) -> X; ?{X} -> Y;")
        self.assertEqual(result["Y"], [1.0])

    def test_expression_in_nested_array(self):
        """Выражение внутри вложенных массивов."""
        result = run("1.0 -> X; (list (list ?{X 1.0 +})) -> Y;")
        self.assertEqual(result["Y"], [[2.0]])

    def test_undefined_constant(self):
        """Использование необъявленной константы."""
        with self.assertRaises(ConfigEvalError):
            run("?{X} -> Y;")

    def test_use_before_declaration(self):
        """Константа должна быть объявлена выше по тексту."""
        with self.assertRaises(ConfigEvalError):
            run("?{X} -> Y; 1.0 -> X;")

    def test_redeclaration(self):
        """Повторное объявление запрещено."""
        with self.assertRaises(ConfigEvalError):
            run("1.0 -> X; 2.0 -> X;")

    def test_not_enough_arguments(self):
        """Не хватает аргументов для операции."""
        with self.assertRaises(ConfigEvalError):
            run("?{1.0 +} -> A;")

    def test_leftover_values(self):
        """В стеке осталось больше одного значения."""
        with self.assertRaises(ConfigEvalError):
            run("?{1.0 2.0} -> A;")

    def test_sqrt_of_negative(self):
        """Корень из отрицательного числа."""
        with self.assertRaises(ConfigEvalError):
            run("?{1.0 2.0 - sqrt} -> A;")

    def test_operation_on_array(self):
        """Арифметика над массивом запрещена."""
        with self.assertRaises(ConfigEvalError):
            run("(list 1.0) -> X; ?{X 1.0 +} -> Y;")

    def test_overflow(self):
        """Слишком большой результат."""
        big = "9" * 308 + ".0"
        with self.assertRaises(ConfigEvalError):
            run(f"?{{{big} {big} +}} -> A;")


if __name__ == "__main__":
    unittest.main()
