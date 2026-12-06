"""Дымовые тесты для класса TextProcessor."""

import unittest
from textproc.factories import create_prefix_adder, create_replacer
from textproc.pipeline import TextProcessor


class TestPipeline(unittest.TestCase):
    def test_process_order_and_len(self) -> None:
        steps = [create_replacer("мир", "Python"), create_prefix_adder("> ")]
        processor = TextProcessor(steps)

        self.assertEqual(len(processor), 2)
        result = processor.process("Привет мир")
        self.assertEqual(result, "> Привет Python")

    def test_iter_returns_functions(self) -> None:
        f1 = create_replacer("a", "b")
        f2 = create_prefix_adder("!")
        processor = TextProcessor([f1, f2])

        collected = list(processor)
        self.assertEqual(collected, [f1, f2])


if __name__ == "__main__":
    unittest.main()
