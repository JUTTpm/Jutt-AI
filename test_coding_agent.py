
from core.ollama_engine import OllamaEngine
from core.project_manager import ProjectManager
from core.file_manager import FileManager
from core.planner import PlannerAgent
from core.coding_agent import CodingAgent


print("JUTT AI CODING AGENT TESTİ")
print("=" * 45)

engine = OllamaEngine()

project_manager = ProjectManager()
file_manager = FileManager(project_manager)
planner = PlannerAgent(engine)
coding_agent = CodingAgent(file_manager, engine)

try:
    # 1. Proje isteği
    request = """
    Python ile basit bir hesap makinesi oluştur.
    Toplama, çıkarma, çarpma ve bölme işlemleri olsun.
    """

    # 2. Proje oluştur
    project = project_manager.create_project(
        name="Coding Agent Test",
        description=request
    )

    print("\nProje oluşturuldu:", project["name"])

    # 3. Plan hazırla
    print("\nProje planlanıyor...")

    plan = planner.create_plan(
        user_request=request,
        project_name=project["name"]
    )

    planner.print_plan(plan)

    # 4. Kodları üret
    print("\nKod üretimi başlıyor...")

    result = coding_agent.execute_plan(
        project["id"],
        plan
    )

    print("\nSONUÇ")
    print("=" * 45)
    print("Başarı:", result["success"])
    print("Tamamlanan görevler:", result["completed_tasks"])
    print("Toplam görev:", result["total_tasks"])

    print("\nOluşturulan dosyalar:")

    for item in file_manager.list_files(project["id"]):
        print("-", item["path"])

    print("\nProje klasörü:")
    print(project["path"])

except Exception as error:
    print("\nTEST HATASI:", error)
