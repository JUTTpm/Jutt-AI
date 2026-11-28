
import unittest

from core.repair_verification_agent import RepairVerificationAgent


class RepairVerificationAgentTests(unittest.TestCase):

    def setUp(self):
        self.agent = RepairVerificationAgent()

    def test_valid_repair(self):
        original = """
def add(a, b):
    return a - b
"""

        repaired = """
def add(a, b):
    return a + b
"""

        report = self.agent.verify(
            "test-project",
            "calculator.py",
            original,
            repaired,
            {"success": True, "total_tests": 1}
        )

        self.assertTrue(report["success"])
        self.assertTrue(report["checks"]["syntax_valid"])
        self.assertTrue(report["checks"]["tests_passed"])

    def test_syntax_error_is_rejected(self):
        original = """
def add(a, b):
    return a - b
"""

        repaired = """
def add(a, b)
    return a + b
"""

        report = self.agent.verify(
            "test-project",
            "calculator.py",
            original,
            repaired
        )

        self.assertFalse(report["success"])
        self.assertFalse(report["checks"]["syntax_valid"])

    def test_empty_file_is_rejected(self):
        report = self.agent.verify(
            "test-project",
            "calculator.py",
            "print('hello')",
            "   "
        )

        self.assertFalse(report["success"])
        self.assertFalse(report["checks"]["not_empty"])

    def test_failed_tests_are_rejected(self):
        original = "def add(a, b):\n    return a - b\n"
        repaired = "def add(a, b):\n    return a + b\n"

        report = self.agent.verify(
            "test-project",
            "calculator.py",
            original,
            repaired,
            {"success": False, "total_tests": 1}
        )

        self.assertFalse(report["success"])
        self.assertFalse(report["checks"]["tests_passed"])

    def test_interface_change_is_reported(self):
        original = """
def calculate_total(price, quantity):
    return price * quantity
"""

        repaired = """
def calculate_total(price):
    return price
"""

        report = self.agent.verify(
            "test-project",
            "pricing.py",
            original,
            repaired
        )

        self.assertTrue(report["success"])
        self.assertTrue(
            any(
                "İmzası" in warning
                for warning in report["warnings"]
            )
        )

    def test_unsafe_path_is_rejected(self):
        with self.assertRaises(ValueError):
            self.agent.verify(
                "test-project",
                "../outside.py",
                "print('old')",
                "print('new')"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
