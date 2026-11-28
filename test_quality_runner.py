
from core.project_manager import ProjectManager
from core.file_manager import FileManager
from core.quality_agent import QualityAgent


def main():
    project_manager = ProjectManager()
    file_manager = FileManager(project_manager)
    quality_agent = QualityAgent(file_manager)

    projects = project_manager.list_projects()

    if not projects:
        print("Test edilecek proje bulunamadı.")
        return

    project = projects[-1]
    project_id = project["id"]

    print("Proje:", project["name"])

    report = quality_agent.inspect_project(project_id)
    quality_agent.print_report(report)

    print("\nGERÇEK TEST ÇALIŞTIRMA")

    result = quality_agent.run_tests(
        project_id,
        approved=True
    )

    print("Sonuç:", result["message"])
    print("Çalıştırılan test sayısı:", result["tests_run"])
    print("Başarı:", result["success"])

    if result["stdout"]:
        print("\nÇIKTI:")
        print(result["stdout"])

    if result["stderr"]:
        print("\nHATA ÇIKTISI:")
        print(result["stderr"])


if __name__ == "__main__":
    main()
