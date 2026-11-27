"""Тесты командной строки и примеров."""
import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

from confconv.cli import EXIT_FAIL, EXIT_OK, main

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def run_cli(text, output):
    """Запускает main с заданным стандартным вводом."""
    stdin = io.TextIOWrapper(io.BytesIO(text.encode("utf-8")))
    stderr = io.StringIO()
    with mock.patch("sys.stdin", stdin), redirect_stderr(stderr):
        code = main(["-o", output])
    return code, stderr.getvalue()


class CliTest(unittest.TestCase):
    """Работа main()."""

    def setUp(self):
        """Создаёт временную папку."""
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = os.path.join(self.tmp.name, "out.yaml")

    def test_success(self):
        """Успешная трансляция пишет файл."""
        code, _ = run_cli("1.0 -> A;", self.out)
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(Path(self.out).read_text("utf-8"), "A: 1.0\n")

    def test_syntax_error(self):
        """Синтаксическая ошибка: код 1 и сообщение."""
        code, err = run_cli("1.0 -> ;", self.out)
        self.assertEqual(code, EXIT_FAIL)
        self.assertIn("синтаксическая ошибка", err)
        self.assertFalse(os.path.exists(self.out))

    def test_eval_error(self):
        """Ошибка вычисления: код 1 и сообщение."""
        code, err = run_cli("?{X} -> A;", self.out)
        self.assertEqual(code, EXIT_FAIL)
        self.assertIn("не объявлена", err)

    def test_bad_output_path(self):
        """Недоступный путь вывода."""
        bad = os.path.join(self.tmp.name, "нет", "out.yaml")
        code, err = run_cli("1.0 -> A;", bad)
        self.assertEqual(code, EXIT_FAIL)
        self.assertIn("записи", err)

    def test_bom_is_ignored(self):
        """BOM в начале файла не мешает."""
        code, _ = run_cli("\ufeff1.0 -> A;", self.out)
        self.assertEqual(code, EXIT_OK)

    def test_examples_match_expected(self):
        """Оба примера дают ожидаемый YAML."""
        for name in ("game", "server"):
            with self.subTest(example=name):
                source = (EXAMPLES / f"{name}.conf").read_text("utf-8")
                code, _ = run_cli(source, self.out)
                expected = (EXAMPLES / f"{name}.yaml").read_text("utf-8")
                self.assertEqual(code, EXIT_OK)
                self.assertEqual(Path(self.out).read_text("utf-8"), expected)


if __name__ == "__main__":
    unittest.main()
