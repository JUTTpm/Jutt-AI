
from core.project_manager import ProjectManager
from core.file_manager import FileManager

# Modülleri başlat
project_manager = ProjectManager()
file_manager = FileManager(project_manager)

# Yeni test projesi oluştur
project = project_manager.create_project(
    name="File Manager Test",
    description="Dosya yönetimi testi"
)

project_id = project["id"]

print("Proje oluşturuldu:", project["name"])

# Dosya oluştur
result = file_manager.create_file(
    project_id,
    "main.py",
    'print("Merhaba Jutt AI!")'
)

print("\nDosya oluşturma:", result)

# Dosyayı oku
content = file_manager.read_file(
    project_id,
    "main.py"
)

print("\nDosya içeriği:")
print(content)

# Dosyayı düzenle
file_manager.write_file(
    project_id,
    "main.py",
    'print("Jutt AI dosya yönetimi çalışıyor!")'
)

print("\nGüncellenmiş içerik:")
print(file_manager.read_file(project_id, "main.py"))

# Klasör oluştur
file_manager.create_directory(
    project_id,
    "src"
)

# Dosyaları listele
print("\nProje dosyaları:")
for item in file_manager.list_files(project_id):
    print(item)
