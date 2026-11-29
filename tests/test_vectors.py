"""Проверки трёх векторов длины шесть из этапа 5."""

import unittest

from test_parser import ROOT
from test_vm import assemble
from vm import VirtualMachine


class VectorTests(unittest.TestCase):
    """Каждый результат sqrt записывается в исходную ячейку вектора."""

    def check_vector(self, name, expected):
        """Собирает пример и сравнивает шесть результатов с эталоном."""
        source = ROOT / "examples" / f"{name}.asm"
        code = assemble(source.read_text(encoding="utf-8"))
        self.assertEqual(len(code), 138)
        machine = VirtualMachine(code)
        machine.run()
        for address, value in enumerate(expected, start=1000):
            with self.subTest(address=address):
                self.assertAlmostEqual(machine.memory.read(address), value)
                self.assertIs(type(machine.memory.read(address)), float)
        self.assertEqual(machine.memory.read_bytes(0, len(code)), code)
        self.assertEqual((machine.pc, machine.steps), (138, 18))

    def test_small_squares(self):
        """Ноль и небольшие полные квадраты дают точные корни."""
        self.check_vector("vector_squares", [0, 1, 2, 3, 4, 5])

    def test_larger_squares(self):
        """Второй набор квадратов даёт другой вектор результатов."""
        self.check_vector("vector_larger", [6, 7, 8, 9, 10, 12])

    def test_fractional_roots(self):
        """Проверяются дробные корни, включая максимальную константу."""
        self.check_vector("vector_fractional", [
            1.4142135623730951, 1.7320508075688772,
            2.23606797749979, 3.1622776601683795,
            7.0710678118654755, 32767.99998474121,
        ])
