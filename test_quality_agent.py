
from core.project_manager import ProjectManager
from core.file_manager import FileManager
from core.quality_agent import QualityAgent

print("JUTT AI QUALITY AGENT TESTİ")
print("=" * 45)

project_manager = ProjectManager()
file_manager = FileManager(project_manager)
quality_agent = QualityAgent(file_manager)

project = project_manager.create_project(
    name="Quality Agent Test",
    description="Quality Agent modülünü test etmek."
)

project_id = project["id"]

file_manager.create_file(
    project_id,
    "calculator.py",
    """
def add(a, b):
    return a + b

def divide(a, b):
    if b == 0:
        raise ValueError("Sıfır bölme hatası")
    return a / b
"""
)

file_manager.create_file(
    project_id,
    "test_calculator.py",
    """
from calculator import add

def test_add():
    assert add(2, 3) == 5
"""
)

print("\nProje oluşturuldu:", project["name"])
print("\nKod kontrolü başlıyor...")

report = quality_agent.inspect_project(project_id)
quality_agent.print_report(report)

assert report["success"], "Kod kontrolü başarısız!"
assert report["checked_files"] == 2
assert len(report["test_files"]) == 1

print("\nTEST BAŞARILI!")
print("Proje yolu:", project["path"])
