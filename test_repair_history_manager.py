
import json
import tempfile
import unittest

from pathlib import Path

from core.file_manager import FileManager
from core.project_manager import ProjectManager
from core.repair_history_agent import RepairHistoryAgent
from core.repair_history_manager import RepairHistoryManager


class FakeQualityAgent:
    """Gerçek kod çalıştırmadan test sonuçlarını taklit eder."""

    def __init__(self, result=None):
        self.result = result or {
            "success": True,
            "executed": True,
            "tests_run": 3,
            "message": "Testler başarılı.",
        }

        self.calls = []

    def run_tests(self, project_id, approved=False):
        self.calls.append({
            "project_id": project_id,
            "approved": approved,
        })

        return self.result


class RepairHistoryManagerTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.root = Path(self.temp_dir.name)

        self.project_manager = ProjectManager(
            base_dir=self.root / "projects"
        )

        self.file_manager = FileManager(
            self.project_manager
        )

        project = self.project_manager.create_project(
            "Repair History Manager Test",
            "Onarım geçmişi yönetici testi.",
        )

        self.project_id = project["id"]

        self.history_agent = RepairHistoryAgent(
            self.file_manager,
            history_dir=self.root / "repair_history",
        )

        self.quality_agent = FakeQualityAgent()

        self.manager = RepairHistoryManager(
            self.history_agent,
            self.quality_agent,
        )

        self.original_code = (
            "def calculate():\n"
            "    return 10\n"
        )

        self.repaired_code = (
            "def calculate():\n"
            "    return 20\n"
        )

        self.file_manager.create_file(
        self.project_id,
        "calculator.py",
        self.repaired_code,
)

        result = self.history_agent.record_repair(
            project_id=self.project_id,
            file_path="calculator.py",
            original_code=self.original_code,
            repaired_code=self.repaired_code,
            error_summary="Hesaplama sonucu hatalıydı.",
        )

        self.repair_id = result["repair_id"]

    def tearDown(self):
        self.temp_dir.cleanup()

    def read_code(self):
        return self.file_manager.read_file(
            self.project_id,
            "calculator.py",
        )

    def test_list_history(self):
        """Onarım geçmişi listelenebilmeli."""

        result = self.manager.list_history(
            self.project_id
        )

        self.assertTrue(result["success"])
        self.assertEqual(result["count"], 1)

        self.assertEqual(
            result["history"][0]["repair_id"],
            self.repair_id,
        )

    def test_get_diff(self):
        """Eski ve yeni kod arasındaki fark gösterilmeli."""

        result = self.manager.get_diff(
            self.project_id,
            self.repair_id,
        )

        self.assertTrue(result["success"])

        self.assertIn(
            "-    return 10",
            result["diff"],
        )

        self.assertIn(
            "+    return 20",
            result["diff"],
        )

    def test_successful_rollback_and_test(self):
        """Testler başarılıysa geri alma tamamlanmalı."""

        result = self.manager.rollback_and_test(
            self.project_id,
            self.repair_id,
            approved=True,
        )

        self.assertTrue(result["success"])
        self.assertTrue(result["executed"])

        self.assertEqual(
            self.read_code(),
            self.original_code,
        )

        self.assertEqual(
            len(self.quality_agent.calls),
            1,
        )

        self.assertTrue(
            self.quality_agent.calls[0]["approved"]
        )

        entry = self.history_agent.get_entry(
            self.project_id,
            self.repair_id,
        )

        self.assertTrue(entry["entry"]["rolled_back"])

    def test_failed_test_restores_repaired_code(self):
        """Test başarısızsa onarılmış kod korunmalı."""

        self.quality_agent.result = {
            "success": False,
            "executed": True,
            "tests_run": 3,
            "message": "Testler başarısız.",
        }

        result = self.manager.rollback_and_test(
            self.project_id,
            self.repair_id,
            approved=True,
        )

        self.assertFalse(result["success"])
        self.assertTrue(result["executed"])
        self.assertTrue(result["restored_repaired_code"])

        self.assertEqual(
            self.read_code(),
            self.repaired_code,
        )

        entry = self.history_agent.get_entry(
            self.project_id,
            self.repair_id,
        )

        self.assertFalse(entry["entry"]["rolled_back"])

    def test_rollback_requires_approval(self):
        """Onay olmadan test veya geri alma yapılmamalı."""

        result = self.manager.rollback_and_test(
            self.project_id,
            self.repair_id,
            approved=False,
        )

        self.assertFalse(result["success"])
        self.assertFalse(result["executed"])

        self.assertEqual(
            len(self.quality_agent.calls),
            0,
        )

        self.assertEqual(
            self.read_code(),
            self.repaired_code,
        )

    def test_json_export(self):
        """JSON raporu geçerli JSON olmalı."""

        result = self.manager.export_report(
            self.project_id,
            output_format="json",
        )

        self.assertTrue(result["success"])

        parsed = json.loads(result["content"])

        self.assertEqual(
            parsed["total_repairs"],
            1,
        )

        self.assertEqual(
            parsed["active_count"],
            1,
        )

    def test_text_export(self):
        """Metin raporu oluşturulmalı."""

        result = self.manager.export_report(
            self.project_id,
            output_format="text",
        )

        self.assertTrue(result["success"])

        self.assertIn(
            "JUTT AI - ONARIM GEÇMİŞİ RAPORU",
            result["content"],
        )

        self.assertIn(
            "calculator.py",
            result["content"],
        )

    def test_invalid_export_format(self):
        """Desteklenmeyen rapor biçimi reddedilmeli."""

        result = self.manager.export_report(
            self.project_id,
            output_format="xml",
        )

        self.assertFalse(result["success"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
