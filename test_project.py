from core.project_manager import ProjectManager

manager = ProjectManager()

project = manager.create_project(
    name="İlk Jutt AI Projem",
    description="Project Manager test projesi"
)

print("Oluşturulan proje:")
print(project)

print("\nProjeler:")
print(manager.list_projects())

print("\nProje özeti:")
print(manager.get_project_summary(project["id"]))