
from core.project_manager import ProjectManager
from core.file_manager import FileManager
from core.quality_agent import QualityAgent
from core.self_healing_agent import SelfHealingAgent


def main():
    project_manager = ProjectManager()
    file_manager = FileManager(project_manager)

    quality_agent = QualityAgent(file_manager)
    healing_agent = SelfHealingAgent(
        file_manager,
        max_attempts=2
    )

    projects = project_manager.list_projects()

    if not projects:
        print("Proje bulunamadı.")
        return

    project = projects[-1]

    print("Proje:", project["name"])

    result = healing_agent.run_and_repair(
        project["id"],
        quality_agent,
        approved=True
    )

    print("\nSELF-HEALING RAPORU")
    print("Başarı:", result["success"])
    print("Mesaj:", result["message"])


if __name__ == "__main__":
    main()
