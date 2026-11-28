
import tempfile
import unittest

from pathlib import Path

from core.repair_history_agent import RepairHistoryAgent


class FakeFileManager:
    """Gerçek proje dosyalarına dokunmadan test yapar."""

    def __init__(self):
        self.files = {}

    def read_file(self, project_id, file_path):
        if file_path not in self.files:
            return {
                "success": False,
                "message": "Dosya bulunamadı.",
            }

        return self.files[file_path]

    def write_file(self, project_id, file_path, content):
        self.files[file_path] = content

        return {
            "success": True,
            "message": "Dosya yazıldı.",
        }


class RepairHistoryValidationTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.file_manager = FakeFileManager()

        self.agent = RepairHistoryAgent(
            self.file_manager,
            history_dir=Path(self.temp_dir.name) / "history",
        )

        self.project_id = "validation-test"
        self.file_path = "calculator.py"

        self.original_code = "def add(a, b):\n    return a - b\n"
        self.repaired_code = "def add(a, b):\n    return a + b\n"

        self.file_manager.files[self.file_path] = self.repaired_code

        result = self.agent.record_repair(
            project_id=self.project_id,
            file_path=self.file_path,
            original_code=self.original_code,
            repaired_code=self.repaired_code,
            error_summary="Toplama işlemi hatalıydı.",
        )

        self.repair_id = result["repair_id"]

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_failed_validation_restores_repaired_code(self):
        """Test başarısızsa onarılmış kod korunmalı."""

        def failing_validator():
            return {
                "success": False,
                "message": "Test başarısız.",
            }

        result = self.agent.rollback(
            self.project_id,
            self.repair_id,
            approved=True,
            validator=failing_validator,
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            self.file_manager.files[self.file_path],
            self.repaired_code,
        )

        history = self.agent.get_entry(
            self.project_id,
            self.repair_id,
        )

        self.assertFalse(history["entry"]["rolled_back"])

        self.assertTrue(result["restored_repaired_code"])

    def test_successful_validation_completes_rollback(self):
        """Test başarılıysa geri alma tamamlanmalı."""

        def successful_validator():
            return {
                "success": True,
                "message": "Testler başarılı.",
            }

        result = self.agent.rollback(
            self.project_id,
            self.repair_id,
            approved=True,
            validator=successful_validator,
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            self.file_manager.files[self.file_path],
            self.original_code,
        )

        history = self.agent.get_entry(
            self.project_id,
            self.repair_id,
        )

        self.assertTrue(history["entry"]["rolled_back"])
        self.assertTrue(result["validated"])

    def test_validator_exception_restores_repaired_code(self):
        """Validator hata verirse onarılmış kod korunmalı."""

        def broken_validator():
            raise RuntimeError("Test motoru çöktü.")

        result = self.agent.rollback(
            self.project_id,
            self.repair_id,
            approved=True,
            validator=broken_validator,
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            self.file_manager.files[self.file_path],
            self.repaired_code,
        )

        history = self.agent.get_entry(
            self.project_id,
            self.repair_id,
        )

        self.assertFalse(history["entry"]["rolled_back"])

    def test_rollback_without_validator_still_works(self):
        """Eski kullanım şekli geriye dönük çalışmalı."""

        result = self.agent.rollback(
            self.project_id,
            self.repair_id,
            approved=True,
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            self.file_manager.files[self.file_path],
            self.original_code,
        )

        self.assertFalse(result["validated"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
