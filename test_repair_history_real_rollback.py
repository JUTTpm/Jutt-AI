
import tempfile
import unittest
from pathlib import Path

from core.project_manager import ProjectManager
from core.file_manager import FileManager
from core.repair_history_agent import RepairHistoryAgent


class RealRollbackTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root = Path(self.temp_dir.name)
        self.projects_dir = self.root / "projects"
        self.history_dir = self.root / "history"

        self.projects_dir.mkdir()

        self.project_manager = ProjectManager(
            base_dir=self.projects_dir
        )

        self.file_manager = FileManager(
            self.project_manager
        )

        self.agent = RepairHistoryAgent(
            self.file_manager,
            history_dir=self.history_dir,
        )

        project = self.project_manager.create_project(
            "Real Rollback Test",
            "Gerçek dosya sistemi rollback testi",
        )

        self.project_id = project["id"]
        self.file_path = "calculator.py"

        self.old_code = (
            "def add(a, b):\n"
            "    return a - b\n"
        )

        self.new_code = (
            "def add(a, b):\n"
            "    return a + b\n"
        )

        self.file_manager.create_file(
            self.project_id,
            self.file_path,
            self.new_code,
        )

    def create_history(self):
        return self.agent.record_repair(
            project_id=self.project_id,
            file_path=self.file_path,
            original_code=self.old_code,
            repaired_code=self.new_code,
            error_summary="Toplama fonksiyonu düzeltildi.",
            verification_report={"success": True},
            test_result={"success": True},
        )

    def read_disk_file(self):
        return self.file_manager.read_file(
            self.project_id,
            self.file_path,
        )

    def test_real_successful_rollback(self):
        created = self.create_history()
        self.assertTrue(created["success"])

        result = self.agent.rollback(
            self.project_id,
            created["repair_id"],
            approved=True,
        )

       
        self.assertEqual(self.read_disk_file(), self.old_code)

    def test_real_failed_validation_restores_repaired_code(self):
        created = self.create_history()
        self.assertTrue(created["success"])

        def failed_validator():
            return {
                "success": False,
                "message": "Test başarısız.",
            }

        result = self.agent.rollback(
            self.project_id,
            created["repair_id"],
            approved=True,
            validator=failed_validator,
        )

        self.assertFalse(result["success"])
        self.assertEqual(self.read_disk_file(), self.new_code)

        entry = self.agent.get_entry(
            self.project_id,
            created["repair_id"],
        )

        self.assertFalse(entry["entry"]["rolled_back"])

    def test_real_validator_exception_restores_repaired_code(self):
        created = self.create_history()
        self.assertTrue(created["success"])

        def broken_validator():
            raise RuntimeError("Test sistemi hata verdi.")

        result = self.agent.rollback(
            self.project_id,
            created["repair_id"],
            approved=True,
            validator=broken_validator,
        )

        self.assertFalse(result["success"])
        self.assertEqual(self.read_disk_file(), self.new_code)

    def test_real_modified_file_is_preserved(self):
        created = self.create_history()
        self.assertTrue(created["success"])

        changed_code = (
            "def add(a, b):\n"
            "    return a * b\n"
        )

        self.file_manager.write_file(
            self.project_id,
            self.file_path,
            changed_code,
        )

        result = self.agent.rollback(
            self.project_id,
            created["repair_id"],
            approved=True,
        )

        self.assertFalse(result["success"])
        self.assertEqual(self.read_disk_file(), changed_code)


if __name__ == "__main__":
    unittest.main(verbosity=2)
