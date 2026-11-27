"""Тесты записи YAML."""
import unittest

from confconv.emitter import format_number, to_yaml


class EmitterTest(unittest.TestCase):
    """Форматирование чисел и документа."""

    def test_number_keeps_dot(self):
        """Число всегда записывается с точкой."""
        self.assertEqual(format_number(5.0), "5.0")

    def test_small_number_without_exponent(self):
        """Экспоненциальная запись заменяется обычной."""
        self.assertEqual(format_number(0.00001), "0.00001")

    def test_large_number_without_exponent(self):
        """Очень большое число тоже без экспоненты."""
        self.assertEqual(format_number(1e16), "10000000000000000.0")

    def test_document(self):
        """Документ: имя, массивы и вложенность."""
        constants = {"A": 1.5, "B": [1.0, [2.0, []]]}
        expected = "A: 1.5\nB: [1.0, [2.0, []]]\n"
        self.assertEqual(to_yaml(constants), expected)

    def test_empty_document(self):
        """Пустой набор констант."""
        self.assertEqual(to_yaml({}), "{}\n")

    def test_output_is_valid_yaml(self):
        """Результат читается настоящим YAML-парсером (если он есть)."""
        yaml = self._import_yaml()
        text = to_yaml({"A": 0.00001, "B": [1.0, [2.0]]})
        self.assertEqual(yaml.safe_load(text), {"A": 1e-05, "B": [1.0, [2.0]]})

    def _import_yaml(self):
        """Подключает PyYAML или пропускает тест."""
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML не установлен")
        return yaml


if __name__ == "__main__":
    unittest.main()
