"""Проверки квадратного корня и двойной косвенной адресации."""

import unittest

from memory import ExecutionError
from test_parser import ROOT
from test_vm import assemble, execute
from vm import VirtualMachine


class AluTests(unittest.TestCase):
    """SQRT сохраняет вещественный результат по адресу из ячейки C."""

    def test_square_root_example(self):
        """Проверяются ноль, дробный результат и полный квадрат."""
        text = (ROOT / "examples/sqrt.asm").read_text(encoding="utf-8")
        machine = execute(text)
        self.assertEqual(machine.memory.read(2000), 0.0)
        self.assertAlmostEqual(machine.memory.read(2001), 1.4142135623730951)
        self.assertEqual(machine.memory.read(2002), 9.0)
        self.assertEqual(machine.memory.dump(1000, 1002), {
            "1000": 0, "1001": 2, "1002": 81,
        })
        self.assertEqual(machine.memory.dump(500, 501), {
            "500": 1002, "501": 2002,
        })
        self.assertEqual((machine.pc, machine.steps), (93, 12))

    def test_in_place(self):
        """Один указатель может задавать источник и назначение."""
        machine = execute(
            "M[500] = 1000\nM[1000] = 9\n"
            "M[M[500]] = sqrt(M[M[500]])"
        )
        self.assertEqual(machine.memory.read(1000), 3.0)
        self.assertIs(type(machine.memory.read(1000)), float)
        self.assertEqual(machine.memory.read(500), 1000)

    def test_negative_operand(self):
        """Отрицательное значение памяти вызывает понятную ошибку."""
        machine = VirtualMachine(assemble(
            "M[500] = 1000\nM[M[500]] = sqrt(M[M[500]])"
        ))
        machine.memory.write(1000, -1)
        with self.assertRaisesRegex(ExecutionError, "отрицательного"):
            machine.run()
        self.assertEqual(machine.memory.read(1000), -1)

    def test_invalid_indirect_pointers(self):
        """Оба косвенных адреса должны оставаться целыми числами."""
        for bad_pointer in (500, 501):
            machine = VirtualMachine(assemble(
                "M[M[501]] = sqrt(M[M[500]])"
            ))
            machine.memory.write(500, 1000)
            machine.memory.write(501, 2000)
            machine.memory.write(1000, 9)
            machine.memory.write(bad_pointer, 1.5)
            with self.assertRaises(ExecutionError):
                machine.run()

    def test_copy_fractional_result(self):
        """Чтение и запись памяти сохраняют дробную часть результата."""
        machine = execute("\n".join([
            "M[500] = 1000", "M[1000] = 2",
            "M[M[500]] = sqrt(M[M[500]])",
            "M[502] = M[M[500]]", "M[501] = 2000",
            "M[M[501]] = M[502]",
        ]))
        self.assertAlmostEqual(machine.memory.read(2000), 1.4142135623730951)
