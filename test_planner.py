
from core.ollama_engine import OllamaEngine
from core.planner import PlannerAgent

engine = OllamaEngine()
planner = PlannerAgent(engine)

print("Jutt AI Planner Agent başlatılıyor...\n")

request = """
Python ile gelişmiş bir hesap makinesi uygulaması oluştur.
Toplama, çıkarma, çarpma, bölme ve işlem geçmişi olsun.
"""

try:
    plan = planner.create_plan(
        user_request=request,
        project_name="Gelişmiş Hesap Makinesi"
    )

    planner.print_plan(plan)

    print("\nTEST BAŞARILI!")

except Exception as error:
    print("\nTEST BAŞARISIZ!")
    print("Hata:", error)
