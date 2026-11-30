"""Проверки квадратного корня и двойной косвенной адресации."""

import unittest

from memory import ExecutionError
from test_parser import ROOT
from test_vm import assemble, execute
from vm import VirtualMachine


class AluTests(unittest.TestCase):
    """SQRT сохраняет целый результат по адресу из ячейки C."""

    def test_square_root_example(self):
        """Проверяются ноль, округление вниз и полный квадрат."""
        text = (ROOT / "examples/sqrt.asm").read_text(encoding="utf-8")
        machine = execute(text)
        self.assertEqual(machine.memory.read(2000), 0)
        self.assertEqual(machine.memory.read(2001), 1)
        self.assertEqual(machine.memory.read(2002), 9)
        self.assertEqual(machine.memory.dump(1000, 1002), {
            "1000": 0, "1001": 2, "1002": 81,
        })
        self.assertEqual(machine.memory.dump(500, 501), {
            "500": 1002, "501": 2002,
        })
        self.assertEqual((machine.pc, machine.steps), (93, 12))

    def test_in_place(self):
        """Проверяет тип int и округление около полных квадратов."""
        cases = [(0, 0), (2, 1), (8, 2), (9, 3), (15, 3), (16, 4)]
        cases.append((1073741823, 32767))
        for value, expected in cases:
            with self.subTest(value=value):
                machine = execute(
                    f"M[500] = 1000\nM[1000] = {value}\n"
                    "M[M[500]] = sqrt(M[M[500]])"
                )
                self.assertEqual(machine.memory.read(1000), expected)
                self.assertIs(type(machine.memory.read(1000)), int)
                self.assertEqual(machine.memory.read(500), 1000)

    def test_non_integer_operand(self):
        """Вещественный операнд не преобразуется в целое молча."""
        machine = VirtualMachine(assemble(
            "M[500] = 1000\nM[M[500]] = sqrt(M[M[500]])"
        ))
        machine.memory.write(1000, 2.5)
        with self.assertRaisesRegex(ExecutionError, "должен быть целым"):
            machine.run()
        self.assertEqual(machine.memory.read(1000), 2.5)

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

    def test_copy_integer_result(self):
        """Чтение и запись памяти сохраняют целый результат."""
        machine = execute("\n".join([
            "M[500] = 1000", "M[1000] = 2",
            "M[M[500]] = sqrt(M[M[500]])",
            "M[502] = M[M[500]]", "M[501] = 2000",
            "M[M[501]] = M[502]",
        ]))
        self.assertEqual(machine.memory.read(2000), 1)
        self.assertIs(type(machine.memory.read(2000)), int)
