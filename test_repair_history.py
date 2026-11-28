
import tempfile
import unittest

from pathlib import Path

from core.repair_history_agent import RepairHistoryAgent


class FakeFileManager:
    def __init__(self):
        self.files = {}

    def read_file(self, project_id, file_path):
        key = (project_id, file_path)

        if key not in self.files:
            return {
                "success": False,
                "message": "Dosya bulunamadı.",
            }

        return {
            "success": True,
            "content": self.files[key],
        }

    def write_file(self, project_id, file_path, content):
        self.files[(project_id, file_path)] = content
        return {"success": True}


class RepairHistoryTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.file_manager = FakeFileManager()

        self.agent = RepairHistoryAgent(
            self.file_manager,
            history_dir=Path(self.temp_dir.name) / "history",
        )

        self.project_id = "test_project_123"
        self.file_path = "src/calculator.py"

        self.old_code = (
            "def add(a, b):\n"
            "    return a - b\n"
        )

        self.new_code = (
            "def add(a, b):\n"
            "    return a + b\n"
        )

        self.file_manager.files[
            (self.project_id, self.file_path)
        ] = self.new_code

    def create_history(self):
        return self.agent.record_repair(
            project_id=self.project_id,
            file_path=self.file_path,
            original_code=self.old_code,
            repaired_code=self.new_code,
            error_summary="Toplama fonksiyonu yanlış sonuç veriyordu.",
            verification_report={"success": True},
            test_result={"success": True},
        )

    def test_record_repair(self):
        result = self.create_history()

        self.assertTrue(result["success"])
        self.assertTrue(result["repair_id"])

    def test_list_history(self):
        self.create_history()

        result = self.agent.list_history(self.project_id)

        self.assertTrue(result["success"])
        self.assertEqual(result["count"], 1)
        self.assertEqual(
            result["history"][0]["file_path"],
            self.file_path,
        )

    def test_get_entry(self):
        created = self.create_history()

        result = self.agent.get_entry(
            self.project_id,
            created["repair_id"],
        )

        self.assertTrue(result["success"])
        self.assertEqual(
            result["entry"]["original_code"],
            self.old_code,
        )
        self.assertEqual(
            result["entry"]["repaired_code"],
            self.new_code,
        )

    def test_rollback_requires_approval(self):
        created = self.create_history()

        result = self.agent.rollback(
            self.project_id,
            created["repair_id"],
            approved=False,
        )

        self.assertFalse(result["success"])

        current = self.file_manager.files[
            (self.project_id, self.file_path)
        ]

        self.assertEqual(current, self.new_code)

    def test_successful_rollback(self):
        created = self.create_history()

        result = self.agent.rollback(
            self.project_id,
            created["repair_id"],
            approved=True,
        )

        self.assertTrue(result["success"])

        current = self.file_manager.files[
            (self.project_id, self.file_path)
        ]

        self.assertEqual(current, self.old_code)

    def test_rollback_conflict(self):
        created = self.create_history()

        changed_code = (
            "def add(a, b):\n"
            "    return a * b\n"
        )

        self.file_manager.files[
            (self.project_id, self.file_path)
        ] = changed_code

        result = self.agent.rollback(
            self.project_id,
            created["repair_id"],
            approved=True,
        )

        self.assertFalse(result["success"])

        current = self.file_manager.files[
            (self.project_id, self.file_path)
        ]

        self.assertEqual(current, changed_code)

    def test_unsafe_path_rejected(self):
        with self.assertRaises(ValueError):
            self.agent.record_repair(
                self.project_id,
                "../outside.py",
                self.old_code,
                self.new_code,
            )

    def test_unchanged_code_not_recorded(self):
        result = self.agent.record_repair(
            self.project_id,
            self.file_path,
            self.old_code,
            self.old_code,
        )

        self.assertFalse(result["success"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
