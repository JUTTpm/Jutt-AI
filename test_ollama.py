from core.ollama_engine import OllamaEngine

engine = OllamaEngine()

print("Ollama çalışıyor mu?", engine.is_available())

if engine.is_available():
    print("Yüklü modeller:", engine.get_models())

    cevap = engine.generate_text(
        prompt="Sadece Merhaba yaz.",
        task="chat",
        num_predict=30
    )

    print("Jutt AI cevabı:", cevap)
else:
    print("Ollama'yı başlat ve tekrar dene.")